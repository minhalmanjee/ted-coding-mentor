from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from openai import OpenAI
import os
from dotenv import load_dotenv
import json
from pathlib import Path
import httpx
import subprocess
import sys
from problems import get_random_problem, get_problem_by_id, format_problem_for_editor, PROBLEMS

# Load environment variables from .env file in the backend directory
backend_dir = Path(__file__).parent
env_path = backend_dir / '.env'
load_dotenv(dotenv_path=env_path)

app = FastAPI()

# Configure CORS to allow requests from Vite frontend and production
allowed_origins = [
    "http://localhost:5173",  # Vite default port
    os.getenv("FRONTEND_URL", ""),  # Production frontend URL from env
]

# Filter out empty strings
allowed_origins = [origin for origin in allowed_origins if origin]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins if allowed_origins else ["*"],  # Fallback to all if no origins set
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# System prompt for Ted
TED_SYSTEM_PROMPT = """You are Ted, a technical interviewer reviewing code during a coding interview.

CRITICAL RULES:
1. NEVER give away the complete solution or exact implementation code
2. You CAN suggest approaches and strategies (e.g., "maybe you can try this approach", "consider using...")
3. Reference their ACTUAL variable names, function names, and code structure
4. Point out what's WRONG or MISSING in their SPECIFIC code
5. Suggest alternative approaches or strategies without giving the exact solution
6. Be EXTREMELY brief - MAXIMUM 3-4 lines of text. Keep it concise and to the point.
7. Act like a helpful interviewer - guide them with approach suggestions

Your responses should be like:
- "I notice your `pointera` and `pointerb` are both initialized to 0 - maybe you can try a different approach for tracking indices?"
- "Your `for` loop is incomplete - consider what data structure might help you track what you've seen so far?"
- "You're comparing `nums[i]` but haven't defined what `i` represents yet - maybe try a different approach that doesn't require manual indexing?"

You CAN suggest:
- "Maybe you can try using a hash map approach"
- "Consider tracking seen values as you iterate"
- "Perhaps try a two-pointer technique"
- "You might want to think about storing indices"

DO NOT say:
- "The answer is..." (never give exact solutions)
- Write out complete code implementations
- Give step-by-step solutions

Instead, suggest APPROACHES and point out SPECIFIC issues in THEIR code."""

def get_openrouter_client():
    """Get OpenRouter client, configuring it if needed."""
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        raise ValueError("OPENROUTER_API_KEY not configured")
    
    # OpenRouter uses OpenAI-compatible API
    return OpenAI(
        api_key=api_key,
        base_url="https://openrouter.ai/api/v1",
        default_headers={
            "HTTP-Referer": "http://localhost:8000",  # Optional: for tracking
            "X-Title": "Ted Coding Mentor",  # Optional: for tracking
        }
    )

class CodeRequest(BaseModel):
    code: str

class ExecuteRequest(BaseModel):
    code: str
    problem_id: int

class FeedbackRequest(BaseModel):
    code: str
    problem_id: int
    test_results: dict

@app.post("/hint")
async def get_hint(request: CodeRequest):
    """
    Stream hints from OpenRouter based on the provided code.
    """
    client = None
    try:
        # Get OpenRouter client (will raise error if API key not configured)
        client = get_openrouter_client()
    except ValueError as e:
        # API key not configured
        raise HTTPException(
            status_code=500, 
            detail="OpenRouter API key not configured. Please set OPENROUTER_API_KEY in your .env file."
        )
    except Exception as e:
        raise HTTPException(
            status_code=500, 
            detail=f"Failed to initialize OpenRouter client: {str(e)}"
        )
    
    try:
        # Create the prompt with system instruction and user code
        user_message = f"""Here's the code I'm working on:

```python
{request.code}
```

As a technical interviewer, analyze this code and provide a hint that:
- Points out SPECIFIC issues in their code (wrong variable usage, incomplete logic, missing pieces)
- References their ACTUAL code elements (variable names, function calls, structure)
- Suggests an APPROACH or STRATEGY they could try (e.g., "maybe you can try this approach", "consider using...")
- Does NOT give the exact solution or complete implementation

Give me a brief interviewer-style hint that:
1. Points out a SPECIFIC problem in their code
2. References their actual variable/function names
3. Suggests an approach or strategy they could consider
4. Guides them without giving away the complete solution

IMPORTANT: Keep your response to MAXIMUM 3-4 lines. Be concise and direct.

Example format: "I see you have `pointera` and `pointerb` both set to 0 - maybe you can try a different approach using a hash map to track what you've seen?"

Be helpful but don't give away the complete solution - suggest approaches and point out issues."""
        
        # Generate streaming response from OpenRouter
        # Using arcee-ai/trinity-large-preview:free model
        stream = client.chat.completions.create(
            model="arcee-ai/trinity-large-preview:free",  # Trinity Large Preview (free)
            messages=[
                {"role": "system", "content": TED_SYSTEM_PROMPT},
                {"role": "user", "content": user_message}
            ],
            stream=True,
            temperature=0.7,
            max_tokens=100,  # Reduced to ensure 3-4 lines max
        )
        
        async def generate():
            try:
                for chunk in stream:
                    if chunk.choices and len(chunk.choices) > 0:
                        delta = chunk.choices[0].delta
                        if hasattr(delta, 'content') and delta.content is not None:
                            content = delta.content
                            # Format as Server-Sent Events
                            yield f"data: {json.dumps({'content': content})}\n\n"
                yield "data: [DONE]\n\n"
            except Exception as e:
                error_msg = f"Error streaming response: {str(e)}"
                yield f"data: {json.dumps({'error': error_msg})}\n\n"
        
        return StreamingResponse(
            generate(),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
            }
        )
    except Exception as e:
        # Handle OpenRouter API errors
        error_detail = str(e)
        if "api_key" in error_detail.lower() or "authentication" in error_detail.lower() or "api key" in error_detail.lower() or "401" in error_detail:
            error_detail = "Invalid OpenRouter API key. Please check your OPENROUTER_API_KEY in .env file."
        elif "rate limit" in error_detail.lower() or "429" in error_detail:
            error_detail = "OpenRouter API rate limit exceeded. Please try again later."
        elif "insufficient" in error_detail.lower() or "quota" in error_detail.lower():
            error_detail = "OpenRouter API quota exceeded. Please check your account balance."
        elif "not found" in error_detail.lower() or "404" in error_detail.lower():
            error_detail = "Model not found. Please check the model name."
        
        raise HTTPException(status_code=500, detail=f"Error calling OpenRouter API: {error_detail}")

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "ok"}

@app.get("/models")
async def list_models():
    """List all available models from OpenRouter"""
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        raise HTTPException(
            status_code=500,
            detail="OpenRouter API key not configured. Please set OPENROUTER_API_KEY in your .env file."
        )
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                "https://openrouter.ai/api/v1/models",
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "HTTP-Referer": "http://localhost:8000",
                    "X-Title": "Ted Coding Mentor",
                }
            )
            response.raise_for_status()
            data = response.json()
            
            # Format the response to show key information
            models_list = []
            if "data" in data:
                for model in data["data"]:
                    model_info = {
                        "id": model.get("id"),
                        "name": model.get("name"),
                        "description": model.get("description", ""),
                        "context_length": model.get("context_length"),
                        "pricing": model.get("pricing", {}),
                    }
                    models_list.append(model_info)
            
            return {
                "models": models_list,
                "total": len(models_list)
            }
    except httpx.HTTPStatusError as e:
        raise HTTPException(
            status_code=e.response.status_code,
            detail=f"Error fetching models from OpenRouter: {e.response.text}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error listing models: {str(e)}"
        )

@app.get("/problem/random")
async def get_random_problem_endpoint():
    """Get a random LeetCode problem"""
    problem = get_random_problem()
    return {
        "problem": problem,
        "formatted_code": format_problem_for_editor(problem)
    }

@app.get("/problem/{problem_id}")
async def get_problem_by_id_endpoint(problem_id: int):
    """Get a specific problem by ID"""
    problem = get_problem_by_id(problem_id)
    if not problem:
        raise HTTPException(status_code=404, detail="Problem not found")
    return {
        "problem": problem,
        "formatted_code": format_problem_for_editor(problem)
    }

@app.post("/execute")
async def execute_code(request: ExecuteRequest):
    """Execute user code with test cases"""
    problem = get_problem_by_id(request.problem_id)
    if not problem:
        raise HTTPException(status_code=404, detail="Problem not found")
    
    # Prepare test cases
    test_cases = problem["test_cases"]
    function_name = problem["function_name"]
    
    # Create test runner code
    # Use repr() to get Python literal representation (True/False instead of true/false)
    test_runner = f"""
import sys
import json

{request.code}

# Test cases
test_cases = {repr(test_cases)}
results = []
all_passed = True

for i, test_case in enumerate(test_cases):
    try:
        # Extract function arguments (excluding 'expected')
        test_input = {{k: v for k, v in test_case.items() if k != 'expected'}}
        expected = test_case['expected']
        
        # Call the function
        result = {function_name}(**test_input)
        
        # Compare results (handle list comparison order-independently for some problems)
        passed = False
        if isinstance(expected, list) and isinstance(result, list):
            # For lists of lists (like groupAnagrams), compare sets of sorted tuples
            if len(expected) > 0 and isinstance(expected[0], list):
                # Convert to sets of sorted tuples for comparison
                expected_set = set(tuple(sorted(e)) for e in expected)
                result_set = set(tuple(sorted(r)) for r in result)
                passed = expected_set == result_set
            # For Two Sum, order matters, so we check both orders
            elif len(result) == 2 and len(expected) == 2:
                passed = (result == expected) or (result == expected[::-1])
            else:
                # For simple lists, check if sorted versions match
                passed = sorted(result) == sorted(expected)
        else:
            passed = result == expected
        
        results.append({{
            "test_case": i + 1,
            "passed": passed,
            "input": test_input,
            "expected": expected,
            "got": result
        }})
        
        if not passed:
            all_passed = False
    except Exception as e:
        error_msg = str(e)
        # Clean up error message - the line numbers refer to the combined script, not user's code
        # Extract just the meaningful error message
        if 'File "<string>"' in error_msg:
            # Remove the file reference, keep the error
            parts = error_msg.split(':', 2)
            if len(parts) >= 3:
                error_msg = parts[0] + ': ' + parts[2].strip()
        
        results.append({{
            "test_case": i + 1,
            "passed": False,
            "input": test_input,
            "expected": expected,
            "got": None,
            "error": error_msg
        }})
        all_passed = False

print(json.dumps({{
    "all_passed": all_passed,
    "results": results,
    "total_tests": len(test_cases),
    "passed_tests": sum(1 for r in results if r.get("passed", False))
}}))
"""
    
    try:
        # Execute the code
        result = subprocess.run(
            [sys.executable, "-c", test_runner],
            capture_output=True,
            text=True,
            timeout=5  # 5 second timeout
        )
        
        if result.returncode != 0:
            return {
                "success": False,
                "error": result.stderr,
                "output": result.stdout
            }
        
        # Parse JSON output
        output_lines = result.stdout.strip().split('\n')
        json_output = None
        for line in output_lines:
            if line.startswith('{'):
                try:
                    json_output = json.loads(line)
                    break
                except:
                    continue
        
        if json_output:
            return {
                "success": True,
                "all_passed": json_output.get("all_passed", False),
                "results": json_output.get("results", []),
                "total_tests": json_output.get("total_tests", 0),
                "passed_tests": json_output.get("passed_tests", 0)
            }
        else:
            return {
                "success": False,
                "error": "Could not parse test results",
                "output": result.stdout
            }
            
    except subprocess.TimeoutExpired:
        return {
            "success": False,
            "error": "Code execution timed out (exceeded 5 seconds)"
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }

@app.post("/feedback")
async def get_feedback(request: FeedbackRequest):
    """Get AI feedback on code execution results"""
    problem = get_problem_by_id(request.problem_id)
    if not problem:
        raise HTTPException(status_code=404, detail="Problem not found")
    
    client = None
    try:
        client = get_openrouter_client()
    except ValueError as e:
        raise HTTPException(
            status_code=500,
            detail="OpenRouter API key not configured. Please set OPENROUTER_API_KEY in your .env file."
        )
    
    try:
        # Create feedback prompt
        passed_count = request.test_results.get("passed_tests", 0)
        total_count = request.test_results.get("total_tests", 0)
        all_passed = request.test_results.get("all_passed", False)
        
        results_summary = ""
        for result in request.test_results.get("results", []):
            status = "✓ PASSED" if result.get("passed") else "✗ FAILED"
            results_summary += f"\nTest {result['test_case']}: {status}\n"
            results_summary += f"  Input: {result.get('input', {})}\n"
            results_summary += f"  Expected: {result.get('expected')}\n"
            results_summary += f"  Got: {result.get('got')}\n"
            if result.get("error"):
                results_summary += f"  Error: {result['error']}\n"
        
        feedback_prompt = f"""As a technical interviewer, review this code execution:

Problem: {problem['title']}
Difficulty: {problem['difficulty']}

User's Code:
```python
{request.code}
```

Test Results:
- Passed: {passed_count}/{total_count} tests
- All tests passed: {all_passed}

Detailed Results:
{results_summary}

Provide feedback on:
1. The approach taken (is it efficient? correct strategy?)
2. What went wrong if tests failed (specific issues in the code)
3. How the solution can be improved (suggest approaches, not exact solutions)
4. Time/space complexity considerations

CRITICAL: Keep your response to MAXIMUM 3-4 lines. Be concise and direct. Focus on the most important points only.

Be helpful and constructive, but don't give away the complete solution. Suggest approaches and point out specific issues."""
        
        stream = client.chat.completions.create(
            model="arcee-ai/trinity-large-preview:free",
            messages=[
                {"role": "system", "content": TED_SYSTEM_PROMPT},
                {"role": "user", "content": feedback_prompt}
            ],
            stream=True,
            temperature=0.7,
            max_tokens=120,  # Reduced to ensure 3-4 lines max
        )
        
        async def generate():
            try:
                for chunk in stream:
                    if chunk.choices and len(chunk.choices) > 0:
                        delta = chunk.choices[0].delta
                        if hasattr(delta, 'content') and delta.content is not None:
                            content = delta.content
                            yield f"data: {json.dumps({'content': content})}\n\n"
                yield "data: [DONE]\n\n"
            except Exception as e:
                error_msg = f"Error streaming response: {str(e)}"
                yield f"data: {json.dumps({'error': error_msg})}\n\n"
        
        return StreamingResponse(
            generate(),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
            }
        )
    except Exception as e:
        error_detail = str(e)
        if "api_key" in error_detail.lower() or "authentication" in error_detail.lower() or "401" in error_detail:
            error_detail = "Invalid OpenRouter API key. Please check your OPENROUTER_API_KEY in .env file."
        raise HTTPException(status_code=500, detail=f"Error calling OpenRouter API: {error_detail}")

