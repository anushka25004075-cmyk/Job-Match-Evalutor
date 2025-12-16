"""
Resume & Job Match Evaluator Agent
Analyzes resume-job description match using LangChain with Groq LLM
"""

from langchain.agents import create_tool_calling_agent, AgentExecutor
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.tools import tool
from langchain_core.messages import HumanMessage, AIMessage
from langchain_groq import ChatGroq
from langchain_community.tools.tavily_search import TavilySearchResults
import os
import sys
import json
import re
from typing import Dict, List
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Global chat history
chat_history = []

# =============================================================================
# STEP 1: Define Custom Tools for Resume Analysis
# =============================================================================

@tool
def analyze_skills_match(resume_text: str, job_description: str) -> str:
    """
    Analyze how well resume skills match job requirements.
    
    Args:
        resume_text: The full text of the resume
        job_description: The full job description text
    
    Returns:
        JSON string with matched skills, missing skills, and analysis
    """
    try:
        # Extract keywords from job description (simple approach)
        job_keywords = set(re.findall(r'\b[A-Za-z][A-Za-z0-9+#.]+\b', job_description.lower()))
        resume_keywords = set(re.findall(r'\b[A-Za-z][A-Za-z0-9+#.]+\b', resume_text.lower()))
        
        # Common tech skills and soft skills
        common_skills = {
            'python', 'java', 'javascript', 'react', 'node', 'sql', 'aws', 'docker',
            'kubernetes', 'git', 'agile', 'scrum', 'leadership', 'communication',
            'teamwork', 'management', 'analysis', 'problem-solving', 'c++', 'golang',
            'typescript', 'angular', 'vue', 'mongodb', 'postgresql', 'redis', 'kafka',
            'ci/cd', 'devops', 'machine learning', 'ai', 'deep learning', 'tensorflow',
            'pytorch', 'nlp', 'computer vision', 'data', 'analytics', 'tableau', 'excel'
        }
        
        # Find matched and missing skills
        job_skills = job_keywords.intersection(common_skills)
        resume_skills = resume_keywords.intersection(common_skills)
        
        matched = list(job_skills.intersection(resume_skills))
        missing = list(job_skills - resume_skills)
        
        result = {
            "matched_skills": matched[:15],  # Top 15
            "missing_skills": missing[:10],   # Top 10
            "match_percentage": round((len(matched) / len(job_skills) * 100) if job_skills else 0, 1),
            "total_job_skills": len(job_skills),
            "total_matched": len(matched)
        }
        
        return json.dumps(result, indent=2)
        
    except Exception as e:
        return json.dumps({"error": f"Analysis failed: {str(e)}"})

@tool
def calculate_match_score(resume_text: str, job_description: str) -> str:
    """
    Calculate overall match score between resume and job description.
    
    Args:
        resume_text: The full text of the resume
        job_description: The full job description text
    
    Returns:
        Match score out of 100 with breakdown
    """
    try:
        score_breakdown = {
            "skills_match": 0,
            "experience_relevance": 0,
            "education_match": 0,
            "keyword_density": 0,
            "overall_score": 0
        }
        
        # Skills match (40 points)
        job_words = set(job_description.lower().split())
        resume_words = set(resume_text.lower().split())
        common_words = job_words.intersection(resume_words)
        skills_score = min(40, (len(common_words) / len(job_words) * 40) if job_words else 0)
        score_breakdown["skills_match"] = round(skills_score, 1)
        
        # Experience relevance (30 points)
        experience_keywords = ['years', 'experience', 'worked', 'developed', 'managed', 'led']
        exp_count = sum(1 for word in experience_keywords if word in resume_text.lower())
        exp_score = min(30, exp_count * 5)
        score_breakdown["experience_relevance"] = round(exp_score, 1)
        
        # Education match (15 points)
        education_keywords = ['degree', 'bachelor', 'master', 'phd', 'university', 'college', 'certification']
        edu_count = sum(1 for word in education_keywords if word in resume_text.lower())
        edu_score = min(15, edu_count * 3)
        score_breakdown["education_match"] = round(edu_score, 1)
        
        # Keyword density (15 points)
        job_key_terms = re.findall(r'\b[A-Z][a-z]+\b', job_description)[:20]
        matches = sum(1 for term in job_key_terms if term.lower() in resume_text.lower())
        keyword_score = min(15, (matches / len(job_key_terms) * 15) if job_key_terms else 0)
        score_breakdown["keyword_density"] = round(keyword_score, 1)
        
        # Calculate overall
        score_breakdown["overall_score"] = round(
            score_breakdown["skills_match"] + 
            score_breakdown["experience_relevance"] + 
            score_breakdown["education_match"] + 
            score_breakdown["keyword_density"], 
            1
        )
        
        return json.dumps(score_breakdown, indent=2)
        
    except Exception as e:
        return json.dumps({"error": f"Score calculation failed: {str(e)}"})

@tool
def generate_improvement_suggestions(resume_text: str, job_description: str, missing_skills: str) -> str:
    """
    Generate specific suggestions to improve resume for the job.
    
    Args:
        resume_text: The full text of the resume
        job_description: The full job description text
        missing_skills: JSON string of missing skills from previous analysis
    
    Returns:
        List of actionable improvement suggestions
    """
    try:
        suggestions = []
        
        # Parse missing skills
        try:
            missing = json.loads(missing_skills) if isinstance(missing_skills, str) else missing_skills
            if isinstance(missing, dict) and 'missing_skills' in missing:
                missing_list = missing['missing_skills']
            else:
                missing_list = []
        except:
            missing_list = []
        
        # Suggestion 1: Add missing skills
        if missing_list:
            suggestions.append({
                "category": "Skills Gap",
                "suggestion": f"Add these key skills to your resume: {', '.join(missing_list[:5])}",
                "priority": "High"
            })
        
        # Suggestion 2: Quantify achievements
        if not any(char.isdigit() for char in resume_text[:500]):
            suggestions.append({
                "category": "Impact Metrics",
                "suggestion": "Add quantifiable achievements (e.g., 'Improved performance by 40%', 'Managed team of 10')",
                "priority": "High"
            })
        
        # Suggestion 3: Action verbs
        weak_verbs = ['responsible for', 'worked on', 'helped with']
        if any(verb in resume_text.lower() for verb in weak_verbs):
            suggestions.append({
                "category": "Action Verbs",
                "suggestion": "Replace passive language with strong action verbs (Led, Developed, Implemented, Achieved)",
                "priority": "Medium"
            })
        
        # Suggestion 4: Tailor to job
        suggestions.append({
            "category": "Customization",
            "suggestion": "Mirror job description language and keywords in your resume summary and experience sections",
            "priority": "High"
        })
        
        # Suggestion 5: Format and structure
        if len(resume_text) < 500:
            suggestions.append({
                "category": "Content Length",
                "suggestion": "Expand your resume with more details about projects, achievements, and responsibilities",
                "priority": "Medium"
            })
        
        return json.dumps(suggestions, indent=2)
        
    except Exception as e:
        return json.dumps([{"error": f"Suggestion generation failed: {str(e)}"}])

# =============================================================================
# STEP 2: Create the Agent
# =============================================================================

def create_agent():
    """Initialize and return the agent executor for resume analysis."""
    
    # Initialize the Groq LLM
    llm = ChatGroq(
        model_name="llama-3.3-70b-versatile",
        temperature=0.3,  # Lower temperature for more consistent analysis
        max_tokens=2048,
        timeout=60,
        max_retries=2,
    )
    
    # Initialize Tavily search tool for job market research
    tavily_tool = TavilySearchResults(
        max_results=3,
        search_depth="basic",
        include_answer=True,
        include_raw_content=False
    )
    
    # Define all tools
    tools = [
        analyze_skills_match,
        calculate_match_score,
        generate_improvement_suggestions,
        tavily_tool
    ]
    
    # Create prompt template
    prompt = ChatPromptTemplate.from_messages([
        ("system", """You are an expert Resume & Job Match Evaluator with years of experience in HR and recruitment.

Your capabilities include:
- Analyzing how well a resume matches a job description
- Identifying matched skills and missing skills
- Calculating match scores with detailed breakdowns
- Providing actionable improvement suggestions
- Researching current job market trends using web search

When analyzing resumes:
1. Use analyze_skills_match to identify skill gaps
2. Use calculate_match_score to provide quantitative assessment
3. Use generate_improvement_suggestions for actionable advice
4. Use tavily_search_results_json to research industry standards or specific skills

Be professional, constructive, and specific in your feedback.
Always provide context for your recommendations."""),
        MessagesPlaceholder(variable_name="chat_history"),
        ("human", "{input}"),
        MessagesPlaceholder(variable_name="agent_scratchpad"),
    ])
    
    # Create the agent
    agent = create_tool_calling_agent(llm, tools, prompt)
    
    # Create agent executor
    agent_executor = AgentExecutor(
        agent=agent,
        tools=tools,
        verbose=True,
        handle_parsing_errors=True,
        max_iterations=10,
        max_execution_time=90
    )
    
    return agent_executor

# =============================================================================
# STEP 3: Chat Function with Memory
# =============================================================================

def chat(user_input: str, agent_executor):
    """
    Process user input and maintain chat history.
    
    Args:
        user_input: The user's message
        agent_executor: The agent executor instance
    
    Returns:
        The agent's response
    """
    global chat_history
    
    try:
        if chat_history is None:
            chat_history = []
            
        # Format chat history
        formatted_history = []
        for msg in chat_history:
            if isinstance(msg, tuple) and len(msg) == 2:
                role, content = msg
                if role == "human":
                    formatted_history.append(HumanMessage(content=content))
                elif role == "assistant" and content:
                    if isinstance(content, str):
                        formatted_history.append(AIMessage(content=content))
        
        if agent_executor is None:
            agent_executor = create_agent()
        
        # Prepare input
        input_data = {
            "input": user_input,
            "chat_history": formatted_history or []
        }
        
        # Run agent
        try:
            response = agent_executor.invoke(input_data)
            
            if response is None:
                output = "No response was generated. Please try again."
            elif isinstance(response, dict):
                output = response.get('output', '')
                if not output:
                    output = "I didn't get a proper response. Could you rephrase?"
            elif hasattr(response, 'output') and response.output is not None:
                output = str(response.output)
            else:
                output = str(response) if response is not None else "No response was generated."
                
            if not output or not isinstance(output, str):
                output = "I'm having trouble understanding. Could you rephrase?"
                
        except Exception as e:
            output = f"I encountered an error: {str(e)}. Please try again."
        
        # Update chat history
        if output and output != 'No response generated':
            chat_history.append(("human", user_input))
            chat_history.append(("assistant", output))
        
        # Keep last 20 messages
        if len(chat_history) > 20:
            chat_history = chat_history[-20:]
        
        return output if output else "I'm not sure how to respond. Could you rephrase?"
        
    except Exception as e:
        error_msg = f"Error in chat function: {str(e)}"
        print(error_msg)
        return "I'm sorry, I encountered an error. Please try again."

# =============================================================================
# STEP 4: Main Execution (for testing)
# =============================================================================

if __name__ == "__main__":
    print("=" * 70)
    print("Resume & Job Match Evaluator - Agent Test")
    print("=" * 70)
    print("\n📋 Loading API keys from .env file...")
    
    # Check API keys
    if not os.getenv("GROQ_API_KEY"):
        print("\n⚠️  GROQ_API_KEY not found!")
        print("\nCreate a .env file with:")
        print("GROQ_API_KEY=gsk-your-key-here")
        print("TAVILY_API_KEY=tvly-your-key-here")
        sys.exit(1)
    
    if not os.getenv("TAVILY_API_KEY"):
        print("\n⚠️  TAVILY_API_KEY not found!")
        sys.exit(1)
    
    print("✅ API keys loaded!")
    print("\n🤖 Initializing agent...")
    
    try:
        agent_executor = create_agent()
        print("✅ Agent ready!\n")
    except Exception as e:
        print(f"\n❌ Failed to initialize: {str(e)}")
        sys.exit(1)
    
    print("Test the agent (type 'quit' to exit):\n")
    
    while True:
        try:
            user_input = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n\nGoodbye! 👋")
            break
        
        if not user_input:
            continue
        
        if user_input.lower() in ['quit', 'exit', 'q']:
            print("\nGoodbye! 👋")
            break
        
        try:
            response = chat(user_input, agent_executor)
            print(f"\n🤖 Agent: {response}\n")
        except Exception as e:
            print(f"\n❌ Error: {str(e)}\n")