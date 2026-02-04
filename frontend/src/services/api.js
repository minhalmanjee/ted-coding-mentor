const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

/**
 * Fetches a random problem from the backend
 * @param {string} language - The programming language (python, cpp, java)
 */
export async function fetchRandomProblem(language = 'python') {
  try {
    const response = await fetch(`${API_BASE_URL}/problem/random?language=${language}`)
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`)
    }
    return await response.json()
  } catch (error) {
    // Provide more helpful error messages
    if (error.name === 'TypeError' && error.message.includes('fetch')) {
      throw new Error(`Cannot connect to backend server at ${API_BASE_URL}. Make sure the backend is running.`)
    }
    throw error
  }
}

/**
 * Executes code with test cases
 * @param {string} code - The code to execute
 * @param {number} problemId - The problem ID
 */
export async function executeCode(code, problemId) {
  try {
    const response = await fetch(`${API_BASE_URL}/execute`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ code, problem_id: problemId }),
    })
    
    if (!response.ok) {
      let errorMessage = `HTTP error! status: ${response.status}`
      try {
        const errorData = await response.json()
        errorMessage = errorData.detail || errorData.message || errorMessage
      } catch (e) {
        const text = await response.text()
        errorMessage = text || errorMessage
      }
      throw new Error(errorMessage)
    }
    
    return await response.json()
  } catch (error) {
    // Provide more helpful error messages
    if (error.name === 'TypeError' && error.message.includes('fetch')) {
      throw new Error(`Cannot connect to backend server at ${API_BASE_URL}. Make sure the backend is running.`)
    }
    throw error
  }
}

/**
 * Fetches feedback from Ted based on execution results
 * @param {string} code - The code that was executed
 * @param {number} problemId - The problem ID
 * @param {object} testResults - The test execution results
 * @param {function} onChunk - Callback function called with each chunk of the stream
 * @param {function} onComplete - Callback function called when stream completes
 * @param {function} onError - Callback function called if an error occurs
 */
export async function fetchFeedback(code, problemId, testResults, onChunk, onComplete, onError, signal) {
  try {
    const response = await fetch(`${API_BASE_URL}/feedback`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ code, problem_id: problemId, test_results: testResults }),
      signal: signal,
    })

    if (!response.ok) {
      let errorMessage = `HTTP error! status: ${response.status}`
      try {
        const errorData = await response.json()
        errorMessage = errorData.detail || errorData.message || errorMessage
      } catch (e) {
        const text = await response.text()
        errorMessage = text || errorMessage
      }
      throw new Error(errorMessage)
    }

    const reader = response.body.getReader()
    const decoder = new TextDecoder()
    let buffer = ''

    while (true) {
      const { done, value } = await reader.read()
      
      if (done) {
        break
      }

      if (signal?.aborted) {
        reader.cancel()
        throw new DOMException('Aborted', 'AbortError')
      }

      buffer += decoder.decode(value, { stream: true })
      const lines = buffer.split('\n')
      buffer = lines.pop() || ''

      for (const line of lines) {
        if (line.startsWith('data: ')) {
          const data = line.slice(6)
          
          if (data === '[DONE]') {
            onComplete()
            return
          }

          try {
            const parsed = JSON.parse(data)
            if (parsed.content) {
              onChunk(parsed.content)
            } else if (parsed.error) {
              onError(new Error(parsed.error))
              return
            }
          } catch (e) {
            console.warn('Failed to parse SSE data:', data)
          }
        }
      }
    }

    onComplete()
  } catch (error) {
    // Provide more helpful error messages for network errors
    if (error.name === 'TypeError' && error.message.includes('fetch')) {
      onError(new Error(`Cannot connect to backend server at ${API_BASE_URL}. Make sure the backend is running.`))
    } else if (error.name === 'AbortError') {
      // Don't show error for user-initiated cancellations
      onError(error)
    } else {
      onError(error)
    }
  }
}

/**
 * Fetches a hint from Ted based on the provided code
 * @param {string} code - The code to get a hint for
 * @param {function} onChunk - Callback function called with each chunk of the stream
 * @param {function} onComplete - Callback function called when stream completes
 * @param {function} onError - Callback function called if an error occurs
 */
export async function fetchHint(code, onChunk, onComplete, onError, signal) {
  try {
    const response = await fetch(`${API_BASE_URL}/hint`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ code }),
      signal: signal,
    })

    if (!response.ok) {
      // Try to read error message from response body
      let errorMessage = `HTTP error! status: ${response.status}`
      try {
        const errorData = await response.json()
        errorMessage = errorData.detail || errorData.message || errorMessage
      } catch (e) {
        // If response is not JSON, use default message
        const text = await response.text()
        errorMessage = text || errorMessage
      }
      throw new Error(errorMessage)
    }

    const reader = response.body.getReader()
    const decoder = new TextDecoder()
    let buffer = ''

    while (true) {
      const { done, value } = await reader.read()
      
      if (done) {
        break
      }

      // Check if aborted
      if (signal?.aborted) {
        reader.cancel()
        throw new DOMException('Aborted', 'AbortError')
      }

      buffer += decoder.decode(value, { stream: true })
      const lines = buffer.split('\n')
      buffer = lines.pop() || '' // Keep incomplete line in buffer

      for (const line of lines) {
        if (line.startsWith('data: ')) {
          const data = line.slice(6) // Remove 'data: ' prefix
          
          if (data === '[DONE]') {
            onComplete()
            return
          }

          try {
            const parsed = JSON.parse(data)
            if (parsed.content) {
              onChunk(parsed.content)
            } else if (parsed.error) {
              onError(new Error(parsed.error))
              return
            }
          } catch (e) {
            // Skip invalid JSON
            console.warn('Failed to parse SSE data:', data)
          }
        }
      }
    }

    onComplete()
  } catch (error) {
    // Provide more helpful error messages for network errors
    if (error.name === 'TypeError' && error.message.includes('fetch')) {
      onError(new Error(`Cannot connect to backend server at ${API_BASE_URL}. Make sure the backend is running.`))
    } else if (error.name === 'AbortError') {
      // Don't show error for user-initiated cancellations
      onError(error)
    } else {
      onError(error)
    }
  }
}
