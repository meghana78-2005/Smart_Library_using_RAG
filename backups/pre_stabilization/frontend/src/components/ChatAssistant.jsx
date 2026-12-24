import React, { useState, useRef, useEffect } from 'react';
import { MessageSquare, Send, Sparkles, AlertTriangle, ExternalLink, BookOpen, RefreshCw, MapPin, ChevronDown, ChevronUp } from 'lucide-react';
import { sendChatMessage } from '../services/api';

let msgCounter = 0;
const generateMsgId = (prefix) => `${prefix}_${++msgCounter}`;

const STARTER_PROMPTS = [
  "Which books can help me learn Python programming?",
  "What textbooks are prescribed for Operating Systems in CSE 2-2?",
  "Where is Discrete Mathematics located in the library?",
  "How many copies of Data Structures in C are available to borrow?"
];

export default function ChatAssistant({ onSelectBook }) {
  const [messages, setMessages] = useState([
    {
      id: 'welcome',
      sender: 'assistant',
      text: "Hello! I am your JNTUK R23 Smart Library Assistant. Ask me any question about engineering courses, prescribed textbooks, reference books, or syllabus citations.",
      disclaimers: {
        syllabus_advisory: "Information is derived from JNTUK R23 curriculum syllabus recommendations.",
        simulated_location_advisory: "Shelf locations (e.g. SYN-RACK-...) are synthetic demonstration simulations.",
        inventory_advisory: "Physical copy counts and real-time loan statuses are not tracked in this dataset."
      }
    }
  ]);

  const [inputQuestion, setInputQuestion] = useState('');
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, loading]);

  const handleSend = async (questionToSend) => {
    const q = (questionToSend || inputQuestion).trim();
    if (!q || loading) return;

    const userMessageId = generateMsgId('user');
    const userMsg = {
      id: userMessageId,
      sender: 'user',
      text: q
    };

    setMessages(prev => [...prev, userMsg]);
    setInputQuestion('');
    setLoading(true);

    try {
      const response = await sendChatMessage({ question: q, top_k: 4 });
      const assistantMsg = {
        id: generateMsgId('assistant'),
        sender: 'assistant',
        text: response.answer,
        has_evidence: response.has_evidence,
        recommended_books: response.recommended_books || [],
        citations: response.citations || [],
        disclaimers: response.disclaimers,
        llm_status: response.llm_status
      };
      setMessages(prev => [...prev, assistantMsg]);
    } catch (err) {
      setMessages(prev => [
        ...prev,
        {
          id: generateMsgId('error'),
          sender: 'assistant',
          isError: true,
          text: `Error: Unable to generate response. (${err.message})`,
          lastQuestion: q
        }
      ]);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div className="chat-assistant-container">
      {/* Header */}
      <section className="chat-header">
        <div className="chat-header-left">
          <div className="assistant-avatar">
            <MessageSquare size={22} />
          </div>
          <div>
            <h3>Grounded RAG Conversational Assistant</h3>
            <p>Answers strictly from verified JNTUK R23 curriculum records. Zero hallucinations.</p>
          </div>
        </div>

        <div className="chat-header-badge">
          <Sparkles size={14} />
          <span>Gemini 1.5 Flash + ChromaDB</span>
        </div>
      </section>

      {/* Messages Scroll Area */}
      <div className="chat-messages-area">
        {messages.map((msg) => (
          <div key={msg.id} className={`chat-message-row ${msg.sender}`}>
            {msg.sender === 'assistant' && (
              <div className="msg-avatar">
                <MessageSquare size={16} />
              </div>
            )}

            <div className={`message-bubble ${msg.isError ? 'error-bubble' : ''}`}>
              <div className="message-text">
                {msg.text.split('\n').map((line, idx) => (
                  <p key={idx} className={line.startsWith('#') || line.startsWith('*') ? 'bold-line' : ''}>
                    {line}
                  </p>
                ))}
              </div>

              {/* Recommended Books Preview Cards */}
              {msg.recommended_books && msg.recommended_books.length > 0 && (
                <div className="msg-books-section">
                  <div className="section-label">
                    <BookOpen size={14} /> Recommended Syllabus Books:
                  </div>
                  <div className="msg-books-grid">
                    {msg.recommended_books.map((b) => (
                      <div
                        key={b.book_id}
                        className="msg-book-card"
                        onClick={() => onSelectBook(b)}
                      >
                        <div className="card-top">
                          <span className="badge badge-system">{b.system_book_id}</span>
                          <span className="rec-role-badge">
                            {b.curriculum_mappings?.[0]?.book_role === 'textbook' ? 'Textbook' : 'Reference'}
                          </span>
                        </div>
                        <h5 className="book-card-title">{b.title}</h5>
                        <p className="book-card-author">by {b.author || 'Author not specified'}</p>
                        
                        <div className="book-card-shelf">
                          <MapPin size={12} />
                          <span>{b.simulated_locations?.[0]?.rack_no || 'Location'} / {b.simulated_locations?.[0]?.shelf_no || ''}</span>
                          <span className="sim-chip">Simulated</span>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Traceable Citations Accordion */}
              {msg.citations && msg.citations.length > 0 && (
                <CitationsList citations={msg.citations} />
              )}

              {/* Disclaimers & Advisories */}
              {msg.disclaimers && (
                <div className="msg-disclaimers-card">
                  <AlertTriangle size={14} className="warn-icon" />
                  <div className="disclaimer-notes">
                    <small>{msg.disclaimers.syllabus_advisory}</small>
                    <small>{msg.disclaimers.simulated_location_advisory}</small>
                    <small>{msg.disclaimers.inventory_advisory}</small>
                  </div>
                </div>
              )}

              {/* Retry button for errors */}
              {msg.isError && msg.lastQuestion && (
                <button
                  type="button"
                  className="chat-retry-btn"
                  onClick={() => handleSend(msg.lastQuestion)}
                >
                  <RefreshCw size={14} />
                  <span>Retry Question</span>
                </button>
              )}
            </div>
          </div>
        ))}

        {loading && (
          <div className="chat-message-row assistant">
            <div className="msg-avatar">
              <MessageSquare size={16} />
            </div>
            <div className="message-bubble loading-bubble">
              <RefreshCw size={18} className="spinner" />
              <span>Retrieving syllabus evidence & synthesizing grounded answer...</span>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Starter Prompts */}
      <div className="starter-prompts-bar">
        <span className="starter-label"><Sparkles size={13} /> Suggested Questions:</span>
        <div className="starter-chips-row">
          {STARTER_PROMPTS.map((prompt, idx) => (
            <button
              key={idx}
              type="button"
              className="starter-chip"
              onClick={() => handleSend(prompt)}
              disabled={loading}
            >
              {prompt}
            </button>
          ))}
        </div>
      </div>

      {/* Input Form Bar */}
      <div className="chat-input-bar">
        <textarea
          className="chat-textarea"
          placeholder="Ask a question about JNTUK engineering courses or books..."
          value={inputQuestion}
          onChange={(e) => setInputQuestion(e.target.value)}
          onKeyDown={handleKeyDown}
          rows={1}
          disabled={loading}
        />
        <button
          type="button"
          className="chat-send-btn"
          onClick={() => handleSend()}
          disabled={!inputQuestion.trim() || loading}
          aria-label="Send question"
        >
          {loading ? <RefreshCw size={18} className="spinner" /> : <Send size={18} />}
        </button>
      </div>
    </div>
  );
}

// Collapsible Citations Component
function CitationsList({ citations }) {
  const [isOpen, setIsOpen] = useState(false);

  return (
    <div className="citations-accordion">
      <button
        type="button"
        className="citations-toggle-btn"
        onClick={() => setIsOpen(!isOpen)}
      >
        <span>Syllabus Citations ({citations.length} verified records)</span>
        {isOpen ? <ChevronUp size={16} /> : <ChevronDown size={16} />}
      </button>

      {isOpen && (
        <div className="citations-table-box">
          <table className="citations-table">
            <thead>
              <tr>
                <th>Source ID</th>
                <th>Course</th>
                <th>Role</th>
                <th>Book Title</th>
                <th>Syllabus Document</th>
              </tr>
            </thead>
            <tbody>
              {citations.map((c, idx) => (
                <tr key={idx}>
                  <td className="row-id">#{c.source_row_id}</td>
                  <td><strong>{c.course_title}</strong> ({c.semester})</td>
                  <td>
                    <span className={`badge ${c.book_role === 'textbook' ? 'badge-textbook' : 'badge-ref'}`}>
                      {c.book_role}
                    </span>
                  </td>
                  <td>{c.book_title}</td>
                  <td>
                    {c.source_url ? (
                      <a href={c.source_url} target="_blank" rel="noopener noreferrer" className="pdf-link">
                        <span>Syllabus PDF</span>
                        <ExternalLink size={12} />
                      </a>
                    ) : (
                      'N/A'
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
