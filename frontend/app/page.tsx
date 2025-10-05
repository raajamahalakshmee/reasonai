'use client'

import React, { useState, useRef } from 'react';
import styles from './page.module.css';

export default function ReasonAI() {
  const [inputText, setInputText] = useState('');
  const [outputText, setOutputText] = useState('');
  const [simplificationResult, setSimplificationResult] = useState<{
    text: string;
    glossary: Record<string, string>;
    keywords: string[];
    summary: string;
  }>({ text: '', glossary: {}, keywords: [], summary: '' });
  const [loading, setLoading] = useState(false);
  const [activeSection, setActiveSection] = useState('try');
  const [activeExample, setActiveExample] = useState<string | null>(null);
  const [activeCategory, setActiveCategory] = useState('all');
  const [wordCount, setWordCount] = useState(0);
  const [readingTime, setReadingTime] = useState(0);
  const [progress, setProgress] = useState(0);
  const [progressMessage, setProgressMessage] = useState('');
  const [simplificationLevel, setSimplificationLevel] = useState('child');
  const [outputFormat, setOutputFormat] = useState('paragraph');
  const [language] = useState('en');
  const [targetLanguage, setTargetLanguage] = useState('es');
  const [currentStep, setCurrentStep] = useState(1);
  const [complexityScore, setComplexityScore] = useState(0);
  const [showHelp, setShowHelp] = useState(false);
  const [isReading, setIsReading] = useState(false);
  const [readingText, setReadingText] = useState<'input' | 'output' | null>(null);
  const [isDragging, setIsDragging] = useState(false);
  const [urlInput, setUrlInput] = useState('');
  const [showResourceModal, setShowResourceModal] = useState(false);
  const [resourceModalContent, setResourceModalContent] = useState({ title: '', content: '' });
  const [uploadedFile, setUploadedFile] = useState<{name: string, type: string} | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);


  const exampleTexts = {
    medical: "The patient presents with acute myocardial infarction secondary to coronary artery occlusion. Immediate percutaneous coronary intervention is indicated with adjunctive anti-platelet therapy.",
    legal: "The aforementioned party hereby agrees to indemnify and hold harmless the undersigned from any and all claims, damages, losses, and expenses including reasonable attorney fees.",
    technical: "The algorithm utilizes a CNN neural network architecture with batch normalization layers to achieve state-of-the-art performance on the ImageNet classification benchmark."
  };

  const calculateComplexity = (text: string): number => {
    if (!text.trim()) return 0;
    const sentences = text.split(/[.!?]+/).filter(s => s.trim()).length;
    const words = text.trim().split(/\s+/).filter(word => word).length;
    const syllables = text.toLowerCase().match(/[aeiouy]+/g)?.length || 0;
    
    if (sentences === 0 || words === 0) return 0;
    
    // Simplified readability formula
    const score = 206.835 - (1.015 * (words / sentences)) - (84.6 * (syllables / words));
    return Math.max(0, Math.min(100, Math.round(score)));
  };

  const handleTextInput = (text: string) => {
    setInputText(text);
    const words = text.trim().split(/\s+/).filter(word => word).length;
    setWordCount(words);
    setReadingTime(Math.ceil(words / 200));
    setComplexityScore(calculateComplexity(text));
    
    // Update current step
    if (text.trim()) {
      setCurrentStep(2);
    } else {
      setCurrentStep(1);
      setUploadedFile(null);
    }
  };

  const handleTranslate = async () => {
    if (!inputText.trim()) return;
    setLoading(true);
    setProgress(0);
    
    const progressSteps = [
      { percent: 20, message: "Detecting language..." },
      { percent: 50, message: "Translating text..." },
      { percent: 80, message: "Optimizing translation..." },
      { percent: 100, message: "Complete!" }
    ];
    
    let currentStep = 0;
    const progressInterval = setInterval(() => {
      if (currentStep < progressSteps.length) {
        setProgress(progressSteps[currentStep].percent);
        setProgressMessage(progressSteps[currentStep].message);
        currentStep++;
      } else {
        clearInterval(progressInterval);
      }
    }, 500);
    
    try {
      const response = await fetch('http://localhost:8000/translate', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          text: inputText,
          targetLanguage: targetLanguage
        }),
      });
      
      if (response.ok) {
        const data = await response.json();
        setTimeout(() => {
          setOutputText(data.result);
          setLoading(false);
          clearInterval(progressInterval);
          setCurrentStep(3);
        }, 800);
      } else {
        setTimeout(() => {
          setOutputText(`Translation demo: [${targetLanguage.toUpperCase()}] ${inputText}`);
          setLoading(false);
          clearInterval(progressInterval);
        }, 800);
      }
    } catch (error) {
      setTimeout(() => {
        setOutputText(`Translation demo: [${targetLanguage.toUpperCase()}] ${inputText}`);
        setLoading(false);
        clearInterval(progressInterval);
      }, 1500);
    }
  };

  const handleSimplify = async () => {
    if (!inputText.trim()) return;
    
    setLoading(true);
    setProgress(0);
    setOutputText(''); // Clear previous output
    setSimplificationResult({ text: '', glossary: {}, keywords: [], summary: '' });
    setCurrentStep(3);
    
    // Show initial progress
    setProgress(10);
    setProgressMessage("Preparing to process your text...");
    
    try {
      // Start the progress animation
      const progressInterval = setInterval(() => {
        setProgress(prev => {
          // Slow down as we approach 90%
          const increment = prev < 50 ? 5 : prev < 80 ? 2 : 0.5;
          return Math.min(90, prev + increment);
        });
      }, 200);
      
      // Make the API call
      const response = await fetch('http://localhost:8000/simplify', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          text: inputText,
          style: 'simple',
          language: language,
          simplificationLevel: simplificationLevel === 'child' ? 'very-simple' : 
                              simplificationLevel === 'teen' ? 'moderate' : 
                              simplificationLevel === 'adult' ? 'moderate' : 'professional',
          tone: 'friendly',
          outputFormat: outputFormat === 'paragraph' ? 'simplified' : 
                       outputFormat === 'bullets' ? 'summary' : 
                       outputFormat === 'summary' ? 'summary' : 'simplified'
        }),
      });

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new Error(errorData.detail || 'Failed to process text');
      }

      const data = await response.json();
      clearInterval(progressInterval);
      
      // Process the response
      const result = data.result || '';
      const glossary = data.glossary || {};
      const keywords = data.keywords || [];
      const summary = data.summary || '';
      
      // Update progress to 100%
      setProgress(100);
      setProgressMessage("Processing complete!");
      
      // Store the complete result
      setSimplificationResult({
        text: result,
        glossary,
        keywords,
        summary
      });
      
      // Display the result with a typewriter effect for better UX
      if (result) {
        let i = 0;
        const chunkSize = 50; // Characters to add at a time
        
        const typeChunk = () => {
          if (i < result.length) {
            const chunk = result.substring(i, i + chunkSize);
            setOutputText(prev => (prev || '') + chunk);
            i += chunkSize;
            
            // Calculate progress based on text processed
            const currentProgress = 90 + Math.floor((i / result.length) * 10);
            setProgress(Math.min(100, currentProgress));
            
            // Schedule next chunk
            setTimeout(typeChunk, 0);
          } else {
            // Update metrics when done
            const resultText = typeof result === 'string' ? result : String(result || '');
            const words = resultText.trim().split(/\s+/).filter(word => word).length;
            setWordCount(words);
            setReadingTime(Math.ceil(words / 200));
            setComplexityScore(calculateComplexity(resultText));
            setLoading(false);
          }
        };
        
        // Start the typewriter effect
        typeChunk();
      } else {
        setOutputText("No results returned. Please try again.");
        setLoading(false);
      }
      
    } catch (error) {
      console.error('Error simplifying text:', error);
      setOutputText(`Error: ${error instanceof Error ? error.message : 'Failed to process text. Please try again.'}`);
      setLoading(false);
      setProgress(0);
      setProgressMessage('');
    }
  };

  const loadExample = (type: keyof typeof exampleTexts) => {
    const text = exampleTexts[type];
    handleTextInput(text);
    setOutputText('');
    setActiveExample(type);
  };

  const handleExampleClick = (type: keyof typeof exampleTexts) => {
    // Remove active class from all buttons
    setActiveExample(null);
    // Add active class to clicked button
    setTimeout(() => setActiveExample(type), 10);
    loadExample(type);
  };

  const handleReadAloud = (text: string, type: 'input' | 'output') => {
    if (isReading) {
      speechSynthesis.cancel();
      setIsReading(false);
      setReadingText(null);
      return;
    }

    if (!text.trim()) return;

    const utterance = new SpeechSynthesisUtterance(text);
    utterance.rate = 0.8;
    utterance.pitch = 1;
    utterance.volume = 1;
    
    utterance.onstart = () => {
      setIsReading(true);
      setReadingText(type);
    };
    
    utterance.onend = () => {
      setIsReading(false);
      setReadingText(null);
    };
    
    utterance.onerror = () => {
      setIsReading(false);
      setReadingText(null);
    };

    speechSynthesis.speak(utterance);
  };

  const exportToWord = () => {
    if (!outputText.trim()) return;
    
    const blob = new Blob([outputText], { type: 'application/msword' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'simplified-text.doc';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  };

  const exportToGoogleDocs = () => {
    if (!outputText.trim()) return;
    
    const encodedText = encodeURIComponent(outputText);
    const googleDocsUrl = `https://docs.google.com/document/create?title=Simplified%20Text&body=${encodedText}`;
    window.open(googleDocsUrl, '_blank');
  };

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(true);
  };

  const handleDragLeave = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
    
    const files = Array.from(e.dataTransfer.files);
    if (files.length > 0) {
      handleFileUpload(files[0]);
    }
  };

  const handleFileUpload = async (file: File) => {
    setUploadedFile({ name: file.name, type: file.type });
    
    if (file.type === 'application/pdf') {
      try {
        const formData = new FormData();
        formData.append('file', file);
        
        const response = await fetch('http://localhost:8000/upload', {
          method: 'POST',
          body: formData,
        });
        
        if (response.ok) {
          const data = await response.json();
          const extractedText = data.content || 'Demo PDF content extracted successfully';
          handleTextInput(extractedText);
          // Auto-simplify after successful upload
          setTimeout(() => {
            if (extractedText && extractedText.trim()) {
              handleSimplify();
            }
          }, 500);
        } else {
          // Even on error, use demo content
          const demoText = 'Demo PDF Content: This research paper explores innovative approaches to artificial intelligence in healthcare applications. The study presents methodologies for implementing machine learning algorithms in medical diagnosis systems.';
          handleTextInput(demoText);
          setTimeout(() => {
            handleSimplify();
          }, 500);
        }
      } catch (error) {
        // Use demo content on error
        const demoText = 'Demo PDF Content: This technical document covers advanced software engineering principles and best practices. The content includes detailed analysis of system architecture patterns and performance optimization techniques.';
        handleTextInput(demoText);
        setTimeout(() => {
          handleSimplify();
        }, 500);
      }
    } else {
      const reader = new FileReader();
      reader.onload = (e) => {
        const text = e.target?.result as string;
        handleTextInput(text);
        // Auto-simplify after successful text file upload
        setTimeout(() => {
          if (text && text.trim()) {
            handleSimplify();
          }
        }, 500);
      };
      reader.onerror = () => {
        // Use demo content on error
        const demoText = 'Demo Text File Content: This document contains important information about text processing and natural language understanding. The content demonstrates various techniques for improving readability and comprehension.';
        handleTextInput(demoText);
        setTimeout(() => {
          handleSimplify();
        }, 500);
      };
      reader.readAsText(file);
    }
  };

  const handleUrlSubmit = async () => {
    if (!urlInput.trim()) return;
    
    try {
      // Demo: simulate fetching content from URL
      const demoText = `Research Paper Content from ${urlInput}\n\nAbstract: This paper presents a novel approach to natural language processing using transformer architectures. The methodology involves training large-scale models on diverse datasets to achieve state-of-the-art performance across multiple benchmarks. Our results demonstrate significant improvements in text understanding and generation tasks.\n\nIntroduction: The field of natural language processing has witnessed remarkable advances in recent years, primarily driven by the development of transformer-based architectures...`;
      
      handleTextInput(demoText);
      setUrlInput('');
    } catch (error) {
      alert('Error fetching content from URL. Please try again.');
    }
  };

  const handleResourceAction = (resourceType: string) => {
    const resourceContent = {
      'Writing Guides': 'Writing Guide Content:\n\n1. Use simple, everyday words\n2. Keep sentences short (15-20 words)\n3. Use active voice\n4. Break up long paragraphs\n5. Add headings and bullet points\n\nExample: Instead of "utilize" use "use"\nInstead of "facilitate" use "help"',
      'Best Practices': 'Best Practices for Text Simplification:\n\n• Know your audience\n• Define technical terms\n• Use examples and analogies\n• Test readability scores\n• Get feedback from real users\n\nTip: Aim for 6th-8th grade reading level for general audiences.',
      'Examples': 'Before & After Examples:\n\nBEFORE: "The aforementioned individual demonstrated a propensity for utilizing verbose terminology."\n\nAFTER: "This person liked to use big words."\n\nBEFORE: "Implementation of the solution requires comprehensive analysis."\n\nAFTER: "To use this solution, we need to study it carefully."',
      'Tools': 'Readability Tools:\n\n• Flesch-Kincaid Grade Level\n• Gunning Fog Index\n• SMOG Readability Formula\n• Automated Readability Index\n\nThese tools help measure how easy your text is to read.',
      'Guidelines': 'Style Guidelines Downloaded!\n\nKey Points:\n• Write for your audience\n• Use familiar words\n• Keep it concise\n• Structure clearly\n• Test and revise',
      'Training': 'Training Course Started!\n\nLesson 1: Understanding Your Audience\nLesson 2: Choosing Simple Words\nLesson 3: Writing Clear Sentences\nLesson 4: Organizing Information\nLesson 5: Testing Readability'
    };
    
    const content = resourceContent[resourceType as keyof typeof resourceContent] || 'Resource content coming soon!';
    setResourceModalContent({ title: resourceType, content });
    setShowResourceModal(true);
  };

  const renderContent = () => {
    switch(activeSection) {
      case 'try':
        return (
          <div className={styles.tryPageClean}>
            {/* Hero Section */}
            <div className={styles.tryHero}>
              <h1 className={styles.tryTitle}>✨ Try ReasonAI</h1>
              <p className={styles.trySubtitle}>Transform complex text into clear, understandable language instantly</p>
            </div>

            {/* Progress Steps */}
            <div className={styles.progressSteps}>
              <div className={`${styles.step} ${currentStep >= 1 ? styles.active : ''}`}>
                <span className={styles.stepIcon}>📝</span>
                <span>Enter Text</span>
              </div>
              <div className={styles.stepArrow}>→</div>
              <div className={`${styles.step} ${currentStep >= 2 ? styles.active : ''}`}>
                <span className={styles.stepIcon}>⚙️</span>
                <span>Configure</span>
              </div>
              <div className={styles.stepArrow}>→</div>
              <div className={`${styles.step} ${currentStep >= 3 ? styles.active : ''}`}>
                <span className={styles.stepIcon}>✨</span>
                <span>Get Result</span>
              </div>
            </div>

            {/* Main Content Grid */}
            <div className={styles.tryGrid}>
              {/* Input Section */}
              <div className={styles.inputSection}>
                <div className={styles.sectionHeader}>
                  <h3>📝 Input Text</h3>
                  <div className={styles.headerActions}>
                    <button
                      type="button"
                      className={`${styles.iconBtn} ${readingText === 'input' ? styles.reading : ''}`}
                      onClick={() => handleReadAloud(inputText, 'input')}
                      disabled={!inputText.trim()}
                      title="Read aloud"
                      aria-label="Read input text aloud"
                    >
                      {isReading && readingText === 'input' ? '⏹️' : '🔊'}
                    </button>
                    <button
                      type="button"
                      className={styles.iconBtn}
                      onClick={() => setInputText('')}
                      disabled={!inputText.trim()}
                      title="Clear"
                      aria-label="Clear input text"
                    >
                      🗑️
                    </button>
                  </div>
                </div>
                
                <div 
                  className={`${styles.dropZone} ${isDragging ? styles.dragging : ''}`}
                  onDragOver={handleDragOver}
                  onDragLeave={handleDragLeave}
                  onDrop={handleDrop}
                >
                  <textarea
                    value={inputText}
                    onChange={(e) => handleTextInput(e.target.value)}
                    placeholder="Paste your complex text here, drag & drop a file, or use URL input below..."
                    className={styles.textArea}
                  />
                  {isDragging && (
                    <div className={styles.dragOverlay}>
                      <div className={styles.dragIcon}>📄</div>
                      <p>Drop your file here</p>
                    </div>
                  )}
                </div>
                
                <div className={styles.inputOptions}>
                  <div className={styles.urlInput}>
                    <input
                      type="url"
                      value={urlInput}
                      onChange={(e) => setUrlInput(e.target.value)}
                      placeholder="Enter research paper URL (arXiv, PubMed, etc.)"
                      className={styles.urlField}
                    />
                    <button
                      onClick={handleUrlSubmit}
                      disabled={!urlInput.trim()}
                      className={styles.urlBtn}
                      title="Fetch content from URL"
                    >
                      🔗
                    </button>
                  </div>
                                    <div className={styles.fileUploadContainer}>
                      <label className={styles.fileUploadBtn}>
                        Choose File
                        <input
                          ref={fileInputRef}
                          type="file"
                          accept=".txt,.pdf,.doc,.docx"
                          onChange={(e) => e.target.files?.[0] && handleFileUpload(e.target.files[0])}
                          className={styles.fileInput}
                        />
                      </label>
                      {uploadedFile && (
                        <div className={styles.uploadedFile}>
                          <span>{uploadedFile.name}</span>
                          <button 
                            onClick={(e) => {
                              e.stopPropagation();
                              setUploadedFile(null);
                              setInputText('');
                              if (fileInputRef.current) {
                                fileInputRef.current.value = '';
                              }
                            }}
                            className={styles.deleteFileBtn}
                            title="Remove file"
                          >
                            ×
                          </button>
                        </div>
                      )}
                    </div>
                </div>
                
                <div className={styles.textStats}>
                  <span>{wordCount} words</span>
                  <span>{readingTime} min read</span>
                  <span className={`${styles.complexity} ${
                    complexityScore > 70 ? styles.complexityGood : 
                    complexityScore > 40 ? styles.complexityMedium : 
                    styles.complexityHard
                  }`}>
                    Complexity: {complexityScore}/100
                  </span>
                </div>

                {/* Quick Examples */}
                <div className={styles.quickExamples}>
                  <span>Quick examples:</span>
                  <div className={styles.exampleBtns}>
                    {[
                      { key: 'medical', label: 'Medical' },
                      { key: 'legal', label: 'Legal' },
                      { key: 'technical', label: 'Technical' }
                    ].map(example => (
                      <button
                        key={example.key}
                        onClick={() => handleExampleClick(example.key as keyof typeof exampleTexts)}
                        className={`${styles.exampleBtn} ${activeExample === example.key ? styles.active : ''}`}
                      >
                        {example.label}
                      </button>
                    ))}
                  </div>
                </div>
              </div>

              {/* Settings Section */}
              <div className={styles.settingsSection}>
                <h3>⚙️ Settings</h3>
                
                <div className={styles.settingGroup}>
                  <label>Simplification Level:</label>
                  <select 
                    value={simplificationLevel} 
                    onChange={(e: React.ChangeEvent<HTMLSelectElement>) => setSimplificationLevel(e.target.value)}
                    className={styles.select}
                    aria-label="Simplification level"
                    title="Choose simplification level"
                  >
                    <option value="child">Child-friendly</option>
                    <option value="teen">Teen level</option>
                    <option value="adult">Adult casual</option>
                    <option value="professional">Professional</option>
                  </select>
                </div>
                
                <div className={styles.settingGroup}>
                  <label>Output Format:</label>
                  <select 
                    value={outputFormat} 
                    onChange={(e: React.ChangeEvent<HTMLSelectElement>) => setOutputFormat(e.target.value)}
                    className={styles.select}
                    aria-label="Output format"
                    title="Choose output format"
                  >
                    <option value="paragraph">Paragraph</option>
                    <option value="bullets">Bullet Points</option>
                    <option value="summary">Summary</option>
                  </select>
                </div>

                <div className={styles.actionButtons}>
                  <button 
                    type="button"
                    onClick={handleSimplify}
                    disabled={!inputText.trim() || loading}
                    className={styles.simplifyBtn}
                  >
                    {loading ? 'Processing...' : 'Simplify Text'}
                  </button>
                  <button 
                    type="button"
                    onClick={handleTranslate}
                    disabled={!inputText.trim() || loading}
                    className={styles.translateBtn}
                  >
                    {loading ? 'Translating...' : 'Translate'}
                  </button>
                </div>
                
                <div className={styles.languageSelector}>
                  <label>Translate to:</label>
                  <select 
                    value={targetLanguage} 
                    onChange={(e) => setTargetLanguage(e.target.value)}
                    className={styles.languageSelect}
                    aria-label="Target language"
                    title="Choose target language for translation"
                  >
                    <option value="es">Spanish</option>
                    <option value="fr">French</option>
                    <option value="de">German</option>
                    <option value="it">Italian</option>
                    <option value="pt">Portuguese</option>
                    <option value="zh">Chinese</option>
                    <option value="ja">Japanese</option>
                    <option value="ko">Korean</option>
                    <option value="ar">Arabic</option>
                    <option value="hi">Hindi</option>
                  </select>
                </div>

                {loading && (
                  <div className={styles.loadingBar}>
                    <div className={styles.loadingFill} data-progress={progress}></div>
                    <span className={styles.loadingText}>{progressMessage}</span>
                  </div>
                )}
              </div>

              {/* Output Section */}
              <div className={styles.outputSection}>
                <div className={styles.sectionHeader}>
                  <h3>✨ Simplified Result</h3>
                  {outputText && (
                    <div className={styles.headerActions}>
                      <button
                        className={`${styles.iconBtn} ${readingText === 'output' ? styles.reading : ''}`}
                        onClick={() => handleReadAloud(outputText, 'output')}
                        title="Read aloud"
                      >
                        {isReading && readingText === 'output' ? '⏹️' : '🔊'}
                      </button>
                      <button
                        className={styles.iconBtn}
                        onClick={() => navigator.clipboard.writeText(outputText)}
                        title="Copy"
                      >
                        📋
                      </button>
                      <button
                        className={styles.iconBtn}
                        onClick={exportToWord}
                        title="Export to Word"
                      >
                        📄
                      </button>
                      <button
                        className={styles.iconBtn}
                        onClick={exportToGoogleDocs}
                        title="Open in Google Docs"
                      >
                        📝
                      </button>
                    </div>
                  )}
                </div>
                
                <div className={styles.outputArea}>
                  {outputText ? (
                    <div className={styles.outputContent}>
                      <div className={styles.outputText}>
                        {outputText}
                        {loading && (
                          <div className={styles.loadingIndicator}>
                            <div className={styles.spinner}></div>
                            <span>{progressMessage || 'Processing...'}</span>
                          </div>
                        )}
                      </div>
                      
                      {/* Additional Information */}
                      {!loading && (
                        <div className={styles.additionalInfo}>
                          {simplificationResult.summary && (
                            <div className={styles.infoBox}>
                              <h4>📝 Summary</h4>
                              <p>{simplificationResult.summary}</p>
                            </div>
                          )}
                          
                          {simplificationResult.keywords.length > 0 && (
                            <div className={styles.infoBox}>
                              <h4>🔑 Key Terms</h4>
                              <div className={styles.keywordsList}>
                                {simplificationResult.keywords.map((keyword, i) => (
                                  <span key={i} className={styles.keyword}>
                                    {keyword}
                                  </span>
                                ))}
                              </div>
                            </div>
                          )}
                          
                          {Object.keys(simplificationResult.glossary).length > 0 && (
                            <div className={styles.infoBox}>
                              <h4>📚 Glossary</h4>
                              <dl className={styles.glossary}>
                                {Object.entries(simplificationResult.glossary).map(([term, definition]) => (
                                  <div key={term} className={styles.glossaryItem}>
                                    <dt>{term}</dt>
                                    <dd>{definition}</dd>
                                  </div>
                                ))}
                              </dl>
                            </div>
                          )}
                        </div>
                      )}
                    </div>
                  ) : (
                    <div className={styles.outputPlaceholder}>
                      <div className={styles.placeholderIcon}>✨</div>
                      <p>Your simplified text will appear here</p>
                      <small>Enter text above and click "Simplify" to get started</small>
                    </div>
                  )}
                </div>
              </div>
            </div>

            {/* Help Button */}
            <button 
              className={styles.helpBtn}
              onClick={() => setShowHelp(!showHelp)}
              title="Help"
            >
              ?
            </button>

            {/* Help Panel */}
            {showHelp && (
              <div className={styles.helpPanel}>
                <div className={styles.helpContent}>
                  <h4>Tips & Shortcuts</h4>
                  <ul>
                    <li><kbd>Ctrl+Enter</kbd> - Simplify text</li>
                    <li>Use examples to get started quickly</li>
                    <li>Adjust settings for different audiences</li>
                  </ul>
                  <button onClick={() => setShowHelp(false)}>×</button>
                </div>
              </div>
            )}
          </div>
        );
      
      case 'resources':
        return (
          <div className={styles.sectionContent}>
            <div className={styles.resourcesHero}>
              <h1 className={styles.resourcesTitle}>📚 Learning Resources</h1>
              <p className={styles.resourcesSubtitle}>Master the art of clear communication with our comprehensive guides and tools</p>
            </div>
            
            <div className={styles.resourceCategories}>
              <button 
                className={`${styles.categoryChip} ${activeCategory === 'all' ? styles.active : ''}`}
                onClick={() => setActiveCategory('all')}
              >
                All Resources
              </button>
              <button 
                className={`${styles.categoryChip} ${activeCategory === 'guides' ? styles.active : ''}`}
                onClick={() => setActiveCategory('guides')}
              >
                Writing Guides
              </button>
              <button 
                className={`${styles.categoryChip} ${activeCategory === 'practices' ? styles.active : ''}`}
                onClick={() => setActiveCategory('practices')}
              >
                Best Practices
              </button>
              <button 
                className={`${styles.categoryChip} ${activeCategory === 'examples' ? styles.active : ''}`}
                onClick={() => setActiveCategory('examples')}
              >
                Examples
              </button>
              <button 
                className={`${styles.categoryChip} ${activeCategory === 'tools' ? styles.active : ''}`}
                onClick={() => setActiveCategory('tools')}
              >
                Tools
              </button>
            </div>
            
            <div className={styles.resourceGrid}>
              {(activeCategory === 'all' || activeCategory === 'guides') && (
                <div className={styles.resourceCard}>
                  <span className={styles.resourceIcon}>📖</span>
                  <h3>Writing Guides</h3>
                  <p>Learn the fundamental principles of clear, accessible writing. From sentence structure to vocabulary choices.</p>
                  <button 
                    className={styles.resourceAction}
                    onClick={() => handleResourceAction('Writing Guides')}
                  >
                    <span>📚</span>
                    Read Guide
                  </button>
                </div>
              )}
              
              {(activeCategory === 'all' || activeCategory === 'practices') && (
                <div className={styles.resourceCard}>
                  <span className={styles.resourceIcon}>🎯</span>
                  <h3>Best Practices</h3>
                  <p>Proven strategies for effective text simplification across different industries and document types.</p>
                  <button 
                    className={styles.resourceAction}
                    onClick={() => handleResourceAction('Best Practices')}
                  >
                    <span>⚡</span>
                    View Tips
                  </button>
                </div>
              )}
              
              {(activeCategory === 'all' || activeCategory === 'examples') && (
                <div className={styles.resourceCard}>
                  <span className={styles.resourceIcon}>💡</span>
                  <h3>Before & After Examples</h3>
                  <p>Real-world examples showing complex text transformed into clear, understandable language.</p>
                  <button 
                    className={styles.resourceAction}
                    onClick={() => handleResourceAction('Examples')}
                  >
                    <span>👁️</span>
                    See Examples
                  </button>
                </div>
              )}
              
              {(activeCategory === 'all' || activeCategory === 'tools') && (
                <div className={styles.resourceCard}>
                  <span className={styles.resourceIcon}>🔧</span>
                  <h3>Readability Tools</h3>
                  <p>Free online tools to measure and improve the readability of your content.</p>
                  <button 
                    className={styles.resourceAction}
                    onClick={() => handleResourceAction('Tools')}
                  >
                    <span>🛠️</span>
                    Use Tools
                  </button>
                </div>
              )}
              
              {(activeCategory === 'all' || activeCategory === 'guides') && (
                <div className={styles.resourceCard}>
                  <span className={styles.resourceIcon}>📊</span>
                  <h3>Style Guidelines</h3>
                  <p>Comprehensive style guides for different audiences and communication contexts.</p>
                  <button 
                    className={styles.resourceAction}
                    onClick={() => handleResourceAction('Guidelines')}
                  >
                    <span>📋</span>
                    Download
                  </button>
                </div>
              )}
              
              {(activeCategory === 'all' || activeCategory === 'practices') && (
                <div className={styles.resourceCard}>
                  <span className={styles.resourceIcon}>🎓</span>
                  <h3>Training Materials</h3>
                  <p>Interactive courses and workshops to develop your text simplification skills.</p>
                  <button 
                    className={styles.resourceAction}
                    onClick={() => handleResourceAction('Training')}
                  >
                    <span>🚀</span>
                    Start Learning
                  </button>
                </div>
              )}
            </div>
          </div>
        );
      
      case 'about':
        return (
          <div className={styles.sectionContent}>
            <div className={styles.heroSection}>
              <h1 className={styles.heroTitle}>🧠 About ReasonAI</h1>
              <p className={styles.heroSubtitle}>Making complex text accessible to everyone</p>
            </div>
            
            <div className={styles.aboutContent}>
              <div className={styles.missionCard}>
                <h3>Our Mission</h3>
                <p>We believe everyone deserves to understand complex information. ReasonAI transforms technical jargon, legal documents, and academic papers into clear, accessible language that empowers understanding and decision-making.</p>
              </div>
              
              <div className={styles.statsGrid}>
                <div className={styles.statCard}>
                  <div className={styles.statNumber}>10K+</div>
                  <div className={styles.statLabel}>Documents Simplified</div>
                </div>
                <div className={styles.statCard}>
                  <div className={styles.statNumber}>95%</div>
                  <div className={styles.statLabel}>Readability Improvement</div>
                </div>
                <div className={styles.statCard}>
                  <div className={styles.statNumber}>50+</div>
                  <div className={styles.statLabel}>Languages Supported</div>
                </div>
              </div>
              
              <div className={styles.teamSection}>
                <h3>Meet Our Team</h3>
                <div className={styles.teamGrid}>
                  <div className={styles.teamCard}>
                    <div className={styles.teamAvatar}>👨‍💻</div>
                    <h4>Alex Chen</h4>
                    <p>Lead AI Engineer</p>
                    <span className={styles.teamBio}>Specializes in NLP and text processing algorithms</span>
                  </div>
                  <div className={styles.teamCard}>
                    <div className={styles.teamAvatar}>👩‍🎨</div>
                    <h4>Sarah Kim</h4>
                    <p>UX Designer</p>
                    <span className={styles.teamBio}>Creates intuitive interfaces for complex tools</span>
                  </div>
                  <div className={styles.teamCard}>
                    <div className={styles.teamAvatar}>👨‍🔬</div>
                    <h4>Dr. James Wilson</h4>
                    <p>Linguistics Expert</p>
                    <span className={styles.teamBio}>PhD in Computational Linguistics</span>
                  </div>
                </div>
              </div>
              
              <div className={styles.techStack}>
                <h3>Built With Modern Technology</h3>
                <div className={styles.techTags}>
                  <span className={styles.techTag} onClick={() => alert('Next.js - React framework for production')}>Next.js</span>
                  <span className={styles.techTag} onClick={() => alert('FastAPI - Modern Python web framework')}>FastAPI</span>
                  <span className={styles.techTag} onClick={() => alert('AI/ML - Advanced language models')}>AI/ML</span>
                  <span className={styles.techTag} onClick={() => alert('Python - Backend processing language')}>Python</span>
                  <span className={styles.techTag} onClick={() => alert('TypeScript - Type-safe JavaScript')}>TypeScript</span>
                </div>
              </div>
              
              <div className={styles.contactSection}>
                <h3>Get In Touch</h3>
                <p>Have questions or feedback? We'd love to hear from you!</p>
                <div className={styles.contactButtons}>
                  <button 
                    className={styles.contactButton}
                    onClick={() => alert('Opening email client... support@reasonai.com')}
                  >
                    <span>📧</span>
                    Email Us
                  </button>
                  <button 
                    className={styles.contactButton}
                    onClick={() => alert('Opening feedback form... This would show a contact form!')}
                  >
                    <span>💬</span>
                    Send Feedback
                  </button>
                  <button 
                    className={styles.contactButton}
                    onClick={() => alert('Opening GitHub repository... This would link to our open source code!')}
                  >
                    <span>🐈</span>
                    GitHub
                  </button>
                </div>
              </div>
            </div>
          </div>
        );
      
      case 'login':
        return (
          <div className={styles.sectionContent}>
            <div className={styles.loginHero}>
              <div className={styles.loginContainer}>
                <div className={styles.loginLeft}>
                  <div className={styles.loginWelcome}>
                    <h2>🚀 Welcome to ReasonAI</h2>
                    <p>Join thousands of users who are making complex text simple and accessible.</p>
                  </div>
                  
                  <ul className={styles.loginFeatures}>
                    <li>Save your simplification history</li>
                    <li>Custom simplification preferences</li>
                    <li>Advanced formatting options</li>
                    <li>Priority processing speed</li>
                    <li>Export to multiple formats</li>
                  </ul>
                </div>
                
                <div className={styles.loginRight}>
                  <div className={styles.loginHeader}>
                    <h3>Sign In</h3>
                    <p>Access your ReasonAI account</p>
                  </div>
                  
                  <form className={styles.loginForm} onSubmit={(e) => {
                    e.preventDefault();
                    // Handle login logic here
                    alert('Login functionality would be implemented here!');
                  }}>
                    <div className={styles.inputGroup}>
                      <label className={styles.inputLabel}>Email Address</label>
                      <input 
                        type="email" 
                        placeholder="Enter your email" 
                        className={styles.loginInput}
                        required
                      />
                    </div>
                    
                    <div className={styles.inputGroup}>
                      <label className={styles.inputLabel}>Password</label>
                      <input 
                        type="password" 
                        placeholder="Enter your password" 
                        className={styles.loginInput}
                        required
                      />
                    </div>
                    
                    <div className={styles.loginOptions}>
                      <label className={styles.rememberMe}>
                        <input type="checkbox" />
                        Remember me
                      </label>
                      <a href="#" className={styles.forgotPassword}>Forgot password?</a>
                    </div>
                    
                    <button type="submit" className={styles.loginButton}>
                      Sign In
                    </button>
                  </form>
                  
                  <div className={styles.loginDivider}>
                    <span>or continue with</span>
                  </div>
                  
                  <div className={styles.socialLogin}>
                    <button className={styles.socialButton}>
                      <span>🐈</span>
                      GitHub
                    </button>
                    <button className={styles.socialButton}>
                      <span>🔍</span>
                      Google
                    </button>
                  </div>
                  
                  <p className={styles.loginFooter}>
                    Don't have an account? <a href="#" className={styles.loginLink}>Create one now</a>
                  </p>
                </div>
              </div>
            </div>
          </div>
        );
      
      default: // home
        return (
          <div className={styles.sectionContent}>
            {/* Enhanced Hero Section */}
            <section className={styles.homeHero}>
              <div className={styles.heroBackground}></div>
              <div className={styles.heroContent}>
                <h1 className={styles.heroTitle}>
                  Make <span className={styles.heroHighlight}>Complex Text</span> Simple
                </h1>
                <p className={styles.heroSubheadline}>
                  Simplify any document—legal, medical, technical—in seconds, with AI you can trust.
                </p>
                <div className={styles.heroCTAs}>
                  <button className={styles.ctaPrimary} onClick={() => setActiveSection('try')}>Try It Now</button>
                  <a href="#how-it-works" className={styles.ctaSecondary}>See How It Works</a>
                </div>
              </div>
            </section>

            {/* Benefits Grid */}
            <section className={styles.benefitsSection}>
              <div className={styles.benefitsGrid}>
                <div className={styles.benefitCard}>
                  <div className={styles.benefitIcon}>⚡</div>
                  <h3 className={styles.benefitTitle}>Instant Simplification</h3>
                  <p className={styles.benefitDescription}>Clear, concise summaries in 2 taps</p>
                </div>
                <div className={styles.benefitCard}>
                  <div className={styles.benefitIcon}>📄</div>
                  <h3 className={styles.benefitTitle}>Multi-Format Support</h3>
                  <p className={styles.benefitDescription}>PDF, Docx, web articles</p>
                </div>
                <div className={styles.benefitCard}>
                  <div className={styles.benefitIcon}>🎨</div>
                  <h3 className={styles.benefitTitle}>Customizable Style</h3>
                  <p className={styles.benefitDescription}>From casual to professional tone</p>
                </div>
                <div className={styles.benefitCard}>
                  <div className={styles.benefitIcon}>🔒</div>
                  <h3 className={styles.benefitTitle}>Secure & Private</h3>
                  <p className={styles.benefitDescription}>No data stored without consent</p>
                </div>
              </div>
            </section>

            {/* How It Works */}
            <section className={styles.howItWorksSection} id="how-it-works">
              <h2 className={styles.sectionTitle}>How It Works</h2>
              <div className={styles.stepsContainer}>
                <div className={styles.stepCard}>
                  <div className={styles.stepNumber}>1</div>
                  <h3 className={styles.stepTitle}>Paste or Upload</h3>
                  <p className={styles.stepDescription}>Add your complex text or upload a document</p>
                </div>
                <div className={styles.stepCard}>
                  <div className={styles.stepNumber}>2</div>
                  <h3 className={styles.stepTitle}>Choose Style</h3>
                  <p className={styles.stepDescription}>Select tone, format, and complexity level</p>
                </div>
                <div className={styles.stepCard}>
                  <div className={styles.stepNumber}>3</div>
                  <h3 className={styles.stepTitle}>Get Results</h3>
                  <p className={styles.stepDescription}>Receive simplified output instantly</p>
                </div>
              </div>
            </section>

            {/* Testimonials */}
            <section className={styles.testimonialsSection}>
              <h2 className={styles.sectionTitle}>What Our Users Say</h2>
              <div className={styles.testimonialsGrid}>
                <div className={styles.testimonialCard}>
                  <p className={styles.testimonialQuote}>
                    "Transformed our legal document reviews! What used to take hours now takes minutes."
                  </p>
                  <div className={styles.testimonialAuthor}>
                    <div className={styles.authorAvatar}>👩</div>
                    <div className={styles.authorInfo}>
                      <h4>Sarah Johnson</h4>
                      <p>Legal Consultant</p>
                    </div>
                  </div>
                </div>
                
                <div className={styles.testimonialCard}>
                  <p className={styles.testimonialQuote}>
                    "Perfect for making medical research accessible to patients. Game-changer for our practice."
                  </p>
                  <div className={styles.testimonialAuthor}>
                    <div className={styles.authorAvatar}>👨</div>
                    <div className={styles.authorInfo}>
                      <h4>Dr. Michael Chen</h4>
                      <p>Medical Director</p>
                    </div>
                  </div>
                </div>
                
                <div className={styles.testimonialCard}>
                  <p className={styles.testimonialQuote}>
                    "Our technical documentation is finally readable! Customer support tickets dropped 40%."
                  </p>
                  <div className={styles.testimonialAuthor}>
                    <div className={styles.authorAvatar}>👩</div>
                    <div className={styles.authorInfo}>
                      <h4>Emily Rodriguez</h4>
                      <p>Product Manager</p>
                    </div>
                  </div>
                </div>
              </div>
            </section>

            {/* Trust & Security */}
            <section className={styles.trustSection}>
              <h3 className={styles.sectionTitle}>Your Data is Safe & Private</h3>
              <div className={styles.trustBadges}>
                <div className={styles.trustBadge}>
                  <div className={styles.badgeIcon}>🛡️</div>
                  <span className={styles.badgeText}>GDPR Compliant</span>
                </div>
                <div className={styles.trustBadge}>
                  <div className={styles.badgeIcon}>🔒</div>
                  <span className={styles.badgeText}>SSL Secured</span>
                </div>
                <div className={styles.trustBadge}>
                  <div className={styles.badgeIcon}>🏢</div>
                  <span className={styles.badgeText}>Enterprise Ready</span>
                </div>
              </div>
            </section>

            {/* Resource Highlights */}
            <section className={styles.resourcesSection}>
              <h2 className={styles.sectionTitle}>Learning Resources</h2>
              <div className={styles.resourcesGrid}>
                <div className={styles.resourceCard}>
                  <div className={styles.resourceIcon}>📖</div>
                  <h3 className={styles.resourceTitle}>Writing Guides</h3>
                  <button className={styles.resourceButton} onClick={() => setActiveSection('resources')}>Learn More</button>
                </div>
                <div className={styles.resourceCard}>
                  <div className={styles.resourceIcon}>🎯</div>
                  <h3 className={styles.resourceTitle}>Best Practices</h3>
                  <button className={styles.resourceButton} onClick={() => setActiveSection('resources')}>View Tips</button>
                </div>
                <div className={styles.resourceCard}>
                  <div className={styles.resourceIcon}>💡</div>
                  <h3 className={styles.resourceTitle}>Examples</h3>
                  <button className={styles.resourceButton} onClick={() => setActiveSection('resources')}>See Examples</button>
                </div>
              </div>
            </section>

            {/* Final CTA */}
            <section className={styles.finalCTA}>
              <div className={styles.finalCTAContent}>
                <h2 className={styles.finalCTATitle}>Ready to Simplify?</h2>
                <div className={styles.finalCTAButtons}>
                  <button className={styles.ctaLarge} onClick={() => setActiveSection('login')}>Get Started—Free</button>
                  <button className={styles.ctaSecondaryWhite} onClick={() => setActiveSection('login')}>Or schedule a demo</button>
                </div>
              </div>
            </section>
          </div>
        );
    }
  };

  return (
    <div className={styles.app}>
      {/* Navigation */}
      <nav className={styles.navbar}>
        <div className={styles.navContainer}>
          <div className={styles.logo} onClick={() => setActiveSection('home')}>
            <img src="/IMG-20251004-WA0004.jpg" alt="ReasonAI Logo" className={styles.logoImage} />
            <span className={styles.logoText}>ReasonAI</span>
          </div>
          
          <div className={styles.navLinks}>
            <button 
              onClick={() => setActiveSection('try')}
              className={`${styles.navLink} ${activeSection === 'try' ? styles.active : ''}`}
            >
              Try
            </button>
            <button 
              onClick={() => setActiveSection('resources')}
              className={`${styles.navLink} ${activeSection === 'resources' ? styles.active : ''}`}
            >
              Resources
            </button>
            <button 
              onClick={() => setActiveSection('about')}
              className={`${styles.navLink} ${activeSection === 'about' ? styles.active : ''}`}
            >
              About
            </button>
            <button 
              onClick={() => setActiveSection('login')}
              className={`${styles.navLink} ${activeSection === 'login' ? styles.active : ''}`}
            >
              👤
            </button>
          </div>
        </div>
      </nav>

      {/* Main Content */}
      <main className={styles.main}>
        {renderContent()}
      </main>

      {/* Footer */}
      <footer className={styles.footer}>
        <p>Built with ❤️ for HackAura • Powered by AI</p>
      </footer>

      {/* Resource Modal */}
      {showResourceModal && (
        <div className={styles.modalOverlay} onClick={() => setShowResourceModal(false)}>
          <div className={styles.modalContent} onClick={(e) => e.stopPropagation()}>
            <div className={styles.modalHeader}>
              <h3>📚 {resourceModalContent.title}</h3>
              <button 
                className={styles.modalClose}
                onClick={() => setShowResourceModal(false)}
              >
                ×
              </button>
            </div>
            <div className={styles.modalBody}>
              <pre className={styles.modalText}>{resourceModalContent.content}</pre>
            </div>
            <div className={styles.modalFooter}>
              <button 
                className={styles.modalButton}
                onClick={() => setShowResourceModal(false)}
              >
                Got it!
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}