import { useState, useRef, useEffect } from 'react';
import ReactMarkdown from 'react-markdown';

function App() {
  const [userData, setUserData] = useState({
    age: '',
    income: '',
    gender: 'Any',
    occupation: ''
  });
  const [query, setQuery] = useState('');
  const [messages, setMessages] = useState([
    { role: 'bot', content: 'Hello! I am your AI Government Scheme Assistant. Please fill out your profile on the left and ask me a scheme-related question!' }
  ]);
  const [isLoading, setIsLoading] = useState(false);
  const chatBottomRef = useRef(null);

  const scrollToBottom = () => {
    chatBottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setUserData(prev => ({ ...prev, [name]: value }));
  };

  const handleAsk = async (e) => {
    e.preventDefault();
    if (!query.trim()) return;

    const userMessage = { role: 'user', content: query };
    setMessages(prev => [...prev, userMessage]);
    setQuery('');
    setIsLoading(true);

    try {
      const response = await fetch('http://localhost:5000/ask', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          query: userMessage.content,
          user_data: {
            ...userData,
            age: userData.age ? parseInt(userData.age, 10) : null,
            income: userData.income ? parseInt(userData.income, 10) : null
          }
        })
      });

      const data = await response.json();

      let botResponseContent = '';
      if (data.error) {
        botResponseContent = `**Error:** ${data.error}`;
      } else {
        botResponseContent = data.answer;
        
        // Visualize the retrieved schemes nicely via markdown appends if they weren't in LLM answer (LLM should do it tho)
        if (data.retrieved_schemes && data.retrieved_schemes.length > 0) {
            botResponseContent += '\n\n---\n\n### Scanned Schemes:\n';
            data.retrieved_schemes.forEach(s => {
                const badge = s.is_eligible ? '✅ Eligible' : '❌ Not Eligible';
                botResponseContent += `- **${s.name}** [${badge}]\n`;
            });
        }
      }

      setMessages(prev => [...prev, { role: 'bot', content: botResponseContent }]);
    } catch (err) {
      setMessages(prev => [...prev, { role: 'bot', content: `**Connection Error:** Couldn't connect to backend. Make sure it is running on port 5000.` }]);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="app-container">
      {/* Profile Section */}
      <div className="glass-panel profile-section">
        <h1 className="gradient-text">Profile Setup</h1>
        <p style={{ marginBottom: '20px', fontSize: '0.9rem', color: '#888' }}>
          Provide your details to get personalized scheme recommendations.
        </p>

        <form>
          <div className="form-group">
            <label>Age</label>
            <input 
              type="number" 
              name="age" 
              className="input-field" 
              placeholder="e.g. 24" 
              value={userData.age} 
              onChange={handleInputChange} 
            />
          </div>

          <div className="form-group">
            <label>Annual Income (₹)</label>
            <input 
              type="number" 
              name="income" 
              className="input-field" 
              placeholder="e.g. 200000" 
              value={userData.income} 
              onChange={handleInputChange} 
            />
          </div>

          <div className="form-group">
            <label>Gender</label>
            <select 
              name="gender" 
              className="input-field" 
              value={userData.gender} 
              onChange={handleInputChange}
            >
              <option value="Any">Select...</option>
              <option value="Male">Male</option>
              <option value="Female">Female</option>
              <option value="Transgender">Transgender</option>
            </select>
          </div>

          <div className="form-group">
            <label>Occupation</label>
            <select 
              name="occupation" 
              className="input-field" 
              value={userData.occupation} 
              onChange={handleInputChange}
            >
              <option value="">Select...</option>
              <option value="student">Student</option>
              <option value="employed">Employed</option>
              <option value="unemployed">Unemployed</option>
              <option value="farmer">Farmer</option>
              <option value="daily_wage">Daily Wage</option>
            </select>
          </div>
        </form>
      </div>

      {/* Assistant Section */}
      <div className="glass-panel assistant-section">
        <h2>AI Scheme Assistant</h2>
        
        <div className="chat-box">
          {messages.map((msg, index) => (
            <div key={index} className={`message ${msg.role}`}>
              {msg.role === 'bot' ? (
                <div className="markdown-content">
                  <ReactMarkdown>{msg.content}</ReactMarkdown>
                </div>
              ) : (
                msg.content
              )}
            </div>
          ))}
          {isLoading && (
            <div className="message bot">
              <div className="spinner"></div>
            </div>
          )}
          <div ref={chatBottomRef} />
        </div>

        <form onSubmit={handleAsk} className="query-input-wrapper">
          <input 
            type="text" 
            className="input-field" 
            placeholder="E.g., I'm looking for a housing loan scheme. What are my options?" 
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            disabled={isLoading}
          />
          <button type="submit" className="btn" disabled={isLoading || !query.trim()}>
            Ask AI
          </button>
        </form>
      </div>
    </div>
  );
}

export default App;
