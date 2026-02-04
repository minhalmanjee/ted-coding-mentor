import { useState, useRef, useEffect } from 'react'
import CodeEditor from './components/CodeEditor'
import { fetchHint, fetchRandomProblem, executeCode, fetchFeedback } from './services/api'
import './App.css'

function App() {
  const [code, setCode] = useState('')
  const [hint, setHint] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const [isRunning, setIsRunning] = useState(false)
  const [testResults, setTestResults] = useState(null)
  const [feedback, setFeedback] = useState('')
  const [isLoadingFeedback, setIsLoadingFeedback] = useState(false)
  const [currentProblem, setCurrentProblem] = useState(null)
  const [language, setLanguage] = useState(() => {
    // Load from localStorage or default to 'python'
    const saved = localStorage.getItem('ted_language')
    return saved || 'python'
  })
  const [outputMode, setOutputMode] = useState(() => {
    // Load from localStorage or default to 'both'
    const saved = localStorage.getItem('ted_output_mode')
    return saved || 'both' // 'both', 'audio', 'text'
  })
  const [theme, setTheme] = useState(() => {
    // Load from localStorage or default to 'dark'
    const saved = localStorage.getItem('ted_theme')
    return saved || 'dark'
  })
  const abortControllerRef = useRef(null)
  const feedbackAbortControllerRef = useRef(null)
  const previousHintRef = useRef('')
  const previousFeedbackRef = useRef('')

  // Save output mode to localStorage when it changes
  useEffect(() => {
    localStorage.setItem('ted_output_mode', outputMode)
  }, [outputMode])

  // Save language to localStorage when it changes
  useEffect(() => {
    localStorage.setItem('ted_language', language)
  }, [language])


  // Initialize theme on mount
  useEffect(() => {
    document.documentElement.setAttribute('data-theme', theme)
  }, [])

  // Fetch random problem on mount
  useEffect(() => {
    loadRandomProblem()
  }, [])

  // Handle language change - reload boilerplate while preserving problem
  const handleLanguageChange = async (newLanguage) => {
    if (newLanguage === language) return
    
    setLanguage(newLanguage)
    
    // If we have a current problem, reload it with the new language
    if (currentProblem) {
      try {
        const response = await fetch(`${import.meta.env.VITE_API_URL || 'http://localhost:8000'}/problem/${currentProblem.id}?language=${newLanguage}`)
        if (response.ok) {
          const data = await response.json()
          setCode(data.formatted_code)
        }
      } catch (error) {
        console.error('Error loading problem with new language:', error)
      }
    }
  }

  const loadRandomProblem = async () => {
    try {
      const data = await fetchRandomProblem(language)
      setCurrentProblem(data.problem)
      setCode(data.formatted_code)
      setTestResults(null)
      setFeedback('')
      setHint('')
    } catch (error) {
      console.error('Error loading problem:', error)
      // Show error to user
      const errorMsg = error.message || 'Failed to load problem. Make sure the backend server is running.'
      setHint(`Error: ${errorMsg}`)
      if (outputMode === 'both' || outputMode === 'audio') {
        speakHint(errorMsg)
      }
    }
  }

  // Auto-speak when hint changes (only if audio is enabled)
  useEffect(() => {
    if (hint && hint.trim() && !isLoading && hint !== previousHintRef.current && (outputMode === 'both' || outputMode === 'audio')) {
      previousHintRef.current = hint
      
      // Small delay to ensure hint is complete
      const speakTimer = setTimeout(() => {
        speakHint(hint)
      }, 300)

      return () => clearTimeout(speakTimer)
    }
  }, [hint, isLoading, outputMode])

  // Auto-speak when feedback changes (only if audio is enabled)
  useEffect(() => {
    if (feedback && feedback.trim() && !isLoadingFeedback && feedback !== previousFeedbackRef.current && (outputMode === 'both' || outputMode === 'audio')) {
      previousFeedbackRef.current = feedback
      
      const speakTimer = setTimeout(() => {
        speakHint(feedback)
      }, 300)

      return () => clearTimeout(speakTimer)
    }
  }, [feedback, isLoadingFeedback, outputMode])

  const speakHint = (textToSpeak) => {
    if (!textToSpeak || !textToSpeak.trim()) {
      return
    }

    // Cancel any ongoing speech
    window.speechSynthesis.cancel()

    // Get available voices and find a female voice
    const voices = window.speechSynthesis.getVoices()
    let selectedVoice = null

    // Try to find a female voice
    const femaleVoiceNames = ['samantha', 'karen', 'victoria', 'susan', 'kate', 'zira', 'hazel', 'tessa']
    selectedVoice = voices.find(voice => 
      femaleVoiceNames.some(name => voice.name.toLowerCase().includes(name))
    )

    // If no specific female voice found, try to find any non-male voice
    if (!selectedVoice) {
      selectedVoice = voices.find(voice => 
        !voice.name.toLowerCase().includes('male') && 
        !voice.name.toLowerCase().includes('david') &&
        !voice.name.toLowerCase().includes('daniel')
      )
    }

    // Create new speech utterance
    const utterance = new SpeechSynthesisUtterance(textToSpeak)
    utterance.rate = 0.95 // Slightly slower for natural feel
    utterance.pitch = 1.1 // Slightly higher pitch for female voice
    utterance.volume = 1.0
    
    if (selectedVoice) {
      utterance.voice = selectedVoice
    }

    window.speechSynthesis.speak(utterance)
  }

  // Load voices when component mounts
  useEffect(() => {
    const loadVoices = () => {
      window.speechSynthesis.getVoices()
    }
    loadVoices()
    window.speechSynthesis.onvoiceschanged = loadVoices

    return () => {
      window.speechSynthesis.cancel()
      window.speechSynthesis.onvoiceschanged = null
    }
  }, [])

  const askTed = () => {
    // If already loading, stop the request
    if (isLoading) {
      if (abortControllerRef.current) {
        abortControllerRef.current.abort()
        abortControllerRef.current = null
      }
      setIsLoading(false)
      setHint('')
      window.speechSynthesis.cancel()
      return
    }

    // Prevent concurrent inference - if feedback is loading, cancel it first
    if (isLoadingFeedback) {
      if (feedbackAbortControllerRef.current) {
        feedbackAbortControllerRef.current.abort()
        feedbackAbortControllerRef.current = null
      }
      setIsLoadingFeedback(false)
      setFeedback('')
      window.speechSynthesis.cancel()
    }

    // Skip if code is empty or just whitespace
    if (!code || code.trim() === '') {
      return
    }

    setIsLoading(true)
    setHint('')
    // Clear feedback when starting hint inference
    setFeedback('')

    // Create abort controller for cancellation
    abortControllerRef.current = new AbortController()

    let currentHint = ''

    fetchHint(
      code,
      // onChunk - called for each chunk of the stream
      (chunk) => {
        currentHint += chunk
        setHint(currentHint)
      },
      // onComplete - called when stream finishes
      () => {
        setIsLoading(false)
        abortControllerRef.current = null
      },
      // onError - called if an error occurs
      (error) => {
        if (error.name !== 'AbortError') {
          console.error('Error fetching hint:', error)
          const errorMsg = `Sorry, I encountered an error: ${error.message}`
          setHint(errorMsg)
          speakHint(errorMsg)
        } else {
          setHint('')
        }
        setIsLoading(false)
        abortControllerRef.current = null
      },
      abortControllerRef.current.signal
    )
  }

  const runCode = async () => {
    if (!currentProblem || !code || code.trim() === '') {
      return
    }

    // Prevent concurrent inference - if hint is loading, cancel it first
    if (isLoading) {
      if (abortControllerRef.current) {
        abortControllerRef.current.abort()
        abortControllerRef.current = null
      }
      setIsLoading(false)
      setHint('')
      window.speechSynthesis.cancel()
    }

    // Prevent concurrent inference - if feedback is loading, cancel it first
    if (isLoadingFeedback) {
      if (feedbackAbortControllerRef.current) {
        feedbackAbortControllerRef.current.abort()
        feedbackAbortControllerRef.current = null
      }
      setIsLoadingFeedback(false)
      setFeedback('')
      window.speechSynthesis.cancel()
    }

    setIsRunning(true)
    setTestResults(null)
    setFeedback('')
    // Clear hint when starting code execution
    setHint('')

    try {
      const results = await executeCode(code, currentProblem.id)
      setTestResults(results)

      // Automatically fetch feedback after execution
      if (results.success) {
        setIsLoadingFeedback(true)
        feedbackAbortControllerRef.current = new AbortController()
        let currentFeedback = ''

        fetchFeedback(
          code,
          currentProblem.id,
          results,
          (chunk) => {
            currentFeedback += chunk
            setFeedback(currentFeedback)
          },
          () => {
            setIsLoadingFeedback(false)
            feedbackAbortControllerRef.current = null
          },
          (error) => {
            if (error.name !== 'AbortError') {
              console.error('Error fetching feedback:', error)
              const errorMsg = `Error getting feedback: ${error.message}`
              setFeedback(errorMsg)
            } else {
              setFeedback('')
            }
            setIsLoadingFeedback(false)
            feedbackAbortControllerRef.current = null
          },
          feedbackAbortControllerRef.current.signal
        )
      }
    } catch (error) {
      console.error('Error executing code:', error)
      setTestResults({
        success: false,
        error: error.message
      })
    } finally {
      setIsRunning(false)
    }
  }

  return (
    <div className="app-container" data-theme={theme}>
      <div className="editor-panel">
        {currentProblem && (
          <div className="problem-header">
            <h2>{currentProblem.title}</h2>
            <span className={`difficulty-badge ${currentProblem.difficulty.toLowerCase()}`}>
              {currentProblem.difficulty}
            </span>
            <div className="language-selector">
              <label htmlFor="language-select">Language:</label>
              <select
                id="language-select"
                value={language}
                onChange={(e) => handleLanguageChange(e.target.value)}
                className="language-dropdown"
              >
                <option value="python">Python</option>
                <option value="cpp">C++</option>
                <option value="java">Java</option>
              </select>
            </div>
            <button onClick={loadRandomProblem} className="new-problem-btn">
              New Problem
            </button>
            <div className="output-mode-selector">
              <label className={`radio-option ${outputMode === 'both' ? 'active' : ''}`}>
                <input
                  type="radio"
                  name="outputMode"
                  value="both"
                  checked={outputMode === 'both'}
                  onChange={(e) => setOutputMode(e.target.value)}
                />
                <span className="radio-label">📝 🔊 Both</span>
              </label>
              <label className={`radio-option ${outputMode === 'audio' ? 'active' : ''}`}>
                <input
                  type="radio"
                  name="outputMode"
                  value="audio"
                  checked={outputMode === 'audio'}
                  onChange={(e) => setOutputMode(e.target.value)}
                />
                <span className="radio-label">🔊 Audio</span>
              </label>
              <label className={`radio-option ${outputMode === 'text' ? 'active' : ''}`}>
                <input
                  type="radio"
                  name="outputMode"
                  value="text"
                  checked={outputMode === 'text'}
                  onChange={(e) => setOutputMode(e.target.value)}
                />
                <span className="radio-label">📝 Text</span>
              </label>
            </div>
            <button 
              onClick={() => setTheme(theme === 'dark' ? 'light' : 'dark')}
              className="theme-toggle-btn"
              title={theme === 'dark' ? 'Switch to light theme' : 'Switch to dark theme'}
            >
              {theme === 'dark' ? (
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                  <circle cx="12" cy="12" r="5"/>
                  <line x1="12" y1="1" x2="12" y2="3"/>
                  <line x1="12" y1="21" x2="12" y2="23"/>
                  <line x1="4.22" y1="4.22" x2="5.64" y2="5.64"/>
                  <line x1="18.36" y1="18.36" x2="19.78" y2="19.78"/>
                  <line x1="1" y1="12" x2="3" y2="12"/>
                  <line x1="21" y1="12" x2="23" y2="12"/>
                  <line x1="4.22" y1="19.78" x2="5.64" y2="18.36"/>
                  <line x1="18.36" y1="5.64" x2="19.78" y2="4.22"/>
                </svg>
              ) : (
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                  <path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/>
                </svg>
              )}
            </button>
          </div>
        )}
        <div className="editor-wrapper">
          <CodeEditor code={code} onChange={setCode} language={language} theme={theme} />
        </div>
        
        {/* Test Results Display - Horizontal Bar */}
        {testResults && (
          <div className={`test-results-bar ${testResults.success && testResults.all_passed ? 'all-passed' : 'some-failed'}`}>
            <div className="test-results-bar-content">
              <div className="test-results-bar-header">
                <h3>Test Results</h3>
                {testResults.success ? (
                  <span className="test-summary">
                    {testResults.passed_tests}/{testResults.total_tests} tests passed
                  </span>
                ) : (
                  <span className="test-error">Execution Error</span>
                )}
              </div>
              {testResults.success && testResults.results && (
                <div className="test-details-horizontal">
                  {testResults.results.map((result, idx) => (
                    <div key={idx} className={`test-case-horizontal ${result.passed ? 'passed' : 'failed'}`}>
                      <span className="test-status">{result.passed ? '✓' : '✗'}</span>
                      <div className="test-info">
                        <div className="test-number">Test {result.test_case}</div>
                        <div className="test-input">
                          Input: {Object.entries(result.input || {}).map(([key, value]) => 
                            `${key}=${JSON.stringify(value)}`
                          ).join(', ')}
                        </div>
                        {!result.passed && (
                          <div className="test-diff">
                            <div>Expected: {JSON.stringify(result.expected)}</div>
                            <div>Got: {result.got !== null ? JSON.stringify(result.got) : 'Error'}</div>
                            {result.error && <div className="test-error-msg">{result.error}</div>}
                          </div>
                        )}
                        {result.passed && (
                          <div className="test-output">
                            Output: {JSON.stringify(result.got)}
                          </div>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              )}
              {!testResults.success && (
                <div className="execution-error">
                  {testResults.error || 'Unknown error occurred'}
                </div>
              )}
            </div>
            <button 
              className="test-results-close"
              onClick={() => setTestResults(null)}
              title="Close test results"
            >
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5">
                <line x1="18" y1="6" x2="6" y2="18"></line>
                <line x1="6" y1="6" x2="18" y2="18"></line>
              </svg>
            </button>
          </div>
        )}

        {/* Feedback Display - Show only if text mode is enabled */}
        {(feedback || isLoadingFeedback) && (outputMode === 'both' || outputMode === 'text') && (
          <div className={`feedback-popup ${isLoadingFeedback ? 'loading' : ''}`}>
            {isLoadingFeedback ? (
              <div className="feedback-loading">
                <div className="hint-spinner"></div>
                <span>Ted is analyzing...</span>
              </div>
            ) : (
              <div className="feedback-content">
                <h4>Feedback</h4>
                <div className="feedback-text-wrapper">
                  <p>{feedback}</p>
                </div>
              </div>
            )}
            <button 
              className="feedback-popup-close"
              onClick={() => {
                setFeedback('')
                window.speechSynthesis.cancel()
              }}
              title="Close feedback"
            >
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5">
                <line x1="18" y1="6" x2="6" y2="18"></line>
                <line x1="6" y1="6" x2="18" y2="18"></line>
              </svg>
            </button>
          </div>
        )}
        
        {/* Audio-only indicator for feedback when in audio-only mode */}
        {(feedback || isLoadingFeedback) && outputMode === 'audio' && (
          <div className={`feedback-popup audio-only ${isLoadingFeedback ? 'loading' : ''}`}>
            <div className="feedback-loading">
              {isLoadingFeedback ? (
                <>
                  <div className="hint-spinner"></div>
                  <span>Ted is analyzing...</span>
                </>
              ) : (
                <span>🔊 Ted is speaking...</span>
              )}
            </div>
            <button 
              className="feedback-popup-close"
              onClick={() => {
                setFeedback('')
                window.speechSynthesis.cancel()
              }}
              title="Stop speaking"
            >
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5">
                <line x1="18" y1="6" x2="6" y2="18"></line>
                <line x1="6" y1="6" x2="18" y2="18"></line>
              </svg>
            </button>
          </div>
        )}

        <div className="floating-button-container">
          {/* Floating Popup Box - Show only if text mode is enabled */}
          {(hint || isLoading) && (outputMode === 'both' || outputMode === 'text') && (
            <div className={`hint-popup ${isLoading ? 'loading' : ''}`}>
              {isLoading ? (
                <div className="hint-popup-loading">
                  <div className="hint-spinner"></div>
                  <span>Ted is thinking...</span>
                </div>
              ) : (
                <div className="hint-popup-content">
                  <p className="hint-popup-text">{hint}</p>
                </div>
              )}
              <button 
                className="hint-popup-close"
                onClick={() => {
                  setHint('')
                  window.speechSynthesis.cancel()
                }}
                title="Close hint"
              >
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5">
                  <line x1="18" y1="6" x2="6" y2="18"></line>
                  <line x1="6" y1="6" x2="18" y2="18"></line>
                </svg>
              </button>
            </div>
          )}
          
          {/* Audio-only indicator when in audio-only mode */}
          {(hint || isLoading) && outputMode === 'audio' && (
            <div className={`hint-popup audio-only ${isLoading ? 'loading' : ''}`}>
              <div className="hint-popup-loading">
                {isLoading ? (
                  <>
                    <div className="hint-spinner"></div>
                    <span>Ted is thinking...</span>
                  </>
                ) : (
                  <span>🔊 Ted is speaking...</span>
                )}
              </div>
              <button 
                className="hint-popup-close"
                onClick={() => {
                  setHint('')
                  window.speechSynthesis.cancel()
                }}
                title="Stop speaking"
              >
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5">
                  <line x1="18" y1="6" x2="6" y2="18"></line>
                  <line x1="6" y1="6" x2="18" y2="18"></line>
                </svg>
              </button>
            </div>
          )}
          
          {/* Send Button */}
          <button
            onClick={askTed}
            className={`floating-send-button ${isLoading ? 'stop' : 'send'}`}
            disabled={!code || code.trim() === '' || isLoadingFeedback}
            title={isLoading ? 'Stop inference' : isLoadingFeedback ? 'Feedback inference running' : 'Get hint from Ted'}
          >
            {isLoading ? (
              <>
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5">
                  <rect x="6" y="6" width="12" height="12" rx="2"/>
                </svg>
              </>
            ) : (
              <>
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5">
                  <line x1="22" y1="2" x2="11" y2="13"/>
                  <polygon points="22 2 15 22 11 13 2 9 22 2"/>
                </svg>
              </>
            )}
          </button>

          {/* Run Button */}
          <button
            onClick={runCode}
            className={`floating-run-button ${isRunning ? 'running' : ''}`}
            disabled={!code || code.trim() === '' || isRunning || !currentProblem || isLoading || isLoadingFeedback}
            title={isLoading || isLoadingFeedback ? 'Inference running' : 'Run code with test cases'}
          >
            {isRunning ? (
              <>
                <div className="hint-spinner"></div>
              </>
            ) : (
              <>
                <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor">
                  <path d="M8 5v14l11-7z"/>
                </svg>
              </>
            )}
          </button>
        </div>
      </div>
    </div>
  )
}

export default App
