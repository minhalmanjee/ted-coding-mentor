import { Editor } from '@monaco-editor/react'

// Map our language names to Monaco language IDs
const LANGUAGE_MAP = {
  python: 'python',
  cpp: 'cpp',
  java: 'java'
}

export default function CodeEditor({ code, onChange, language = 'python', theme = 'dark' }) {
  const monacoLanguage = LANGUAGE_MAP[language] || 'python'
  const monacoTheme = theme === 'light' ? 'vs' : 'vs-dark'
  
  return (
    <div style={{ height: '100%', width: '100%' }}>
      <Editor
        height="100%"
        language={monacoLanguage}
        theme={monacoTheme}
        value={code}
        onChange={(value) => onChange(value || '')}
        options={{
          minimap: { enabled: true },
          fontSize: 14,
          lineNumbers: 'on',
          roundedSelection: false,
          scrollBeyondLastLine: false,
          automaticLayout: true,
          wordWrap: 'on',
          formatOnPaste: true,
          formatOnType: true,
          tabSize: 4,
          insertSpaces: true,
          detectIndentation: false, // Disable auto-detection, use our settings
          autoIndent: 'full', // Enable full auto-indentation
          smartSelect: true,
          autoClosingBrackets: 'always',
          autoClosingQuotes: 'always',
          autoSurround: 'languageDefined',
          folding: true,
          bracketPairColorization: { enabled: true },
        }}
        onMount={(editor, monaco) => {
          // Configure Python-specific indentation rules
          monaco.languages.setLanguageConfiguration('python', {
            indentationRules: {
              increaseIndentPattern: /^\s*(def|class|if|elif|else|for|while|try|except|finally|with|async\s+def|async\s+for|async\s+with).*:$/,
              decreaseIndentPattern: /^\s*(elif|else|except|finally).*:$/,
            },
            wordPattern: /(-?\d*\.\d\w*)|([^\`\~\!\@\#\%\^\&\*\(\)\-\=\+\[\{\]\}\\\|\;\:\'\"\,\.\<\>\/\?\s]+)/g,
          })
        }}
      />
    </div>
  )
}
