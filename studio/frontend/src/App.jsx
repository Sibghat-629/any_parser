import React, { useState, useEffect, useRef } from 'react';

// Custom lightweight SVG Icons to prevent npm package bloating
const Icons = {
  Document: () => (
    <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7Z"/><path d="M14 2v4a2 2 0 0 0 2 2h4"/><path d="M10 9H8"/><path d="M16 13H8"/><path d="M16 17H8"/></svg>
  ),
  Globe: () => (
    <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><circle cx="12" cy="12" r="10"/><path d="M12 2a14.5 14.5 0 0 0 0 20 14.5 14.5 0 0 0 0-20"/><path d="M2 12h20"/></svg>
  ),
  Cpu: () => (
    <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><rect x="4" y="4" width="16" height="16" rx="2"/><rect x="9" y="9" width="6" height="6" rx="1"/><path d="M9 1v3"/><path d="M15 1v3"/><path d="M9 20v3"/><path d="M15 20v3"/><path d="M20 9h3"/><path d="M20 15h3"/><path d="M1 9h3"/><path d="M1 15h3"/></svg>
  ),
  History: () => (
    <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"/><path d="M3 3v5h5"/><path d="M12 7v5l4 2"/></svg>
  ),
  Settings: () => (
    <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M12.22 2h-.44a2 2 0 0 0-2 2v.18a2 2 0 0 1-1 1.73l-.43.25a2 2 0 0 1-2 0l-.15-.08a2 2 0 0 0-2.73.73l-.22.38a2 2 0 0 0 .73 2.73l.15.1a2 2 0 0 1 1 1.72v.51a2 2 0 0 1-1 1.74l-.15.09a2 2 0 0 0-.73 2.73l.22.38a2 2 0 0 0 2.73.73l.15-.08a2 2 0 0 1 2 0l.43.25a2 2 0 0 1 1 1.73V20a2 2 0 0 0 2 2h.44a2 2 0 0 0 2-2v-.18a2 2 0 0 1 1-1.73l.43-.25a2 2 0 0 1 2 0l.15.08a2 2 0 0 0 2.73-.73l.22-.39a2 2 0 0 0-.73-2.73l-.15-.08a2 2 0 0 1-1-1.74v-.5a2 2 0 0 1 1-1.74l.15-.1a2 2 0 0 0 .73-2.73l-.22-.38a2 2 0 0 0-2.73-.73l-.15.08a2 2 0 0 1-2 0l-.43-.25a2 2 0 0 1-1-1.73V4a2 2 0 0 0-2-2z"/><circle cx="12" cy="12" r="3"/></svg>
  ),
  Upload: () => (
    <svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="17 8 12 3 7 8"/><line x1="12" y1="3" x2="12" y2="15"/></svg>
  ),
  Check: () => (
    <svg xmlns="http://www.w3.org/2000/svg" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round"><polyline points="20 6 9 17 4 12"/></svg>
  ),
  Download: () => (
    <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg>
  ),
  Copy: () => (
    <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><rect x="9" y="9" width="13" height="13" rx="2" ry="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg>
  ),
  Plus: () => (
    <svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round"><line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg>
  )
};

// Custom markdown to HTML engine
const renderMarkdown = (md) => {
  if (!md) return '';
  let html = md;

  // Escape HTML entities to prevent rendering security issues
  html = html
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;');

  // GFM Alert Boxes
  html = html.replace(/&gt;\s*\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]\n([\s\S]*?)(?=(?:\n&gt;|$))/g, (match, type, content) => {
    const colorMap = {
      NOTE: '#3b82f6',
      TIP: '#10b981',
      IMPORTANT: '#6366f1',
      WARNING: '#f59e0b',
      CAUTION: '#ef4444'
    };
    const cleanContent = content.replace(/&gt;\s?/g, '').trim();
    return `<div style="border-left: 4px solid ${colorMap[type]}; background: rgba(255, 255, 255, 0.02); padding: 12px 18px; margin-bottom: 20px; border-radius: 4px;">
      <strong style="color: ${colorMap[type]}; font-size: 12px; display: block; margin-bottom: 6px; letter-spacing: 0.05em;">[${type}]</strong>
      <p style="margin: 0; font-size: 13.5px; color: #e2e8f0;">${cleanContent}</p>
    </div>`;
  });

  // Simple GFM tables
  html = html.replace(/((?:\|.+.+\|(?:\n|\r|$))+)/g, (match) => {
    const rows = match.trim().split('\n');
    if (rows.length < 2) return match;
    
    let tableHtml = '<div style="overflow-x:auto; margin-bottom: 20px;"><table style="width:100%; border-collapse:collapse;">';
    
    rows.forEach((row, index) => {
      if (row.includes('---')) return;
      
      const cols = row.split('|').filter(c => c.trim() !== '').map(c => c.trim());
      if (cols.length === 0) return;
      
      tableHtml += '<tr style="border-bottom: 1px solid rgba(255,255,255,0.08);">';
      cols.forEach(col => {
        const isHeader = index === 0;
        const cellTag = isHeader ? 'th' : 'td';
        const cellStyle = isHeader 
          ? 'padding: 10px 14px; text-align: left; background: rgba(255,255,255,0.02); font-weight:700;' 
          : 'padding: 10px 14px; color: #cbd5e1;';
        
        let cellContent = col.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
        tableHtml += `<${cellTag} style="${cellStyle}">${cellContent}</${cellTag}>`;
      });
      tableHtml += '</tr>';
    });
    
    tableHtml += '</table></div>';
    return tableHtml;
  });

  // Headers (h1, h2, h3)
  html = html.replace(/^# (.*?)$/gm, '<h1 style="font-size:24px; font-weight:800; border-bottom:1px solid rgba(255,255,255,0.1); padding-bottom:8px; margin-top:28px; margin-bottom:16px; color:#fff;">$1</h1>');
  html = html.replace(/^## (.*?)$/gm, '<h2 style="font-size:18px; font-weight:700; margin-top:24px; margin-bottom:12px; color:#fff;">$1</h2>');
  html = html.replace(/^### (.*?)$/gm, '<h3 style="font-size:15px; font-weight:700; margin-top:18px; margin-bottom:8px; color:#fff;">$1</h3>');

  // Bullet Lists
  html = html.replace(/^\s*[-*]\s+(.*?)$/gm, '<li style="margin-left: 20px; margin-bottom: 6px; color: #cbd5e1;">$1</li>');
  html = html.replace(/((?:<li.*?>.*?<\/li>\s*)+)/g, '<ul style="margin-bottom: 16px;">$1</ul>');

  // Bold Text
  html = html.replace(/\*\*(.*?)\*\*/g, '<strong style="color: #fff; font-weight:700;">$1</strong>');

  // Blockquotes
  html = html.replace(/^&gt;\s+(.*?)$/gm, '<blockquote style="border-left: 4px solid var(--accent); background: var(--accent-bg-glow); padding: 12px 18px; margin-bottom: 16px; color: #cbd5e1;">$1</blockquote>');

  // Multi-line code blocks
  html = html.replace(/```(.*?)\n([\s\S]*?)```/g, '<pre style="background: #030712; padding: 16px; border-radius: 6px; border: 1px solid rgba(255,255,255,0.08); overflow-x: auto; margin-bottom: 20px; font-family: monospace; font-size:13px; color:#e2e8f0;"><code>$2</code></pre>');

  // Inline code elements
  html = html.replace(/`(.*?)`/g, '<code style="background: rgba(11,15,25,0.8); border: 1px solid rgba(255,255,255,0.06); padding: 2px 6px; border-radius:4px; font-family: monospace; color:#fb7185; font-size:13px;">$1</code>');

  // Images
  html = html.replace(/!\[(.*?)\]\((.*?)\)/g, '<div style="margin: 16px 0;"><img src="$2" alt="$1" style="max-width:100%; border-radius:6px; border:1px solid rgba(255,255,255,0.1);"/><p style="font-size:11px; color:#64748b; font-style:italic; text-align:center; margin-top:6px;">$1</p></div>');

  // Break lines
  html = html.replace(/\n\n/g, '<p style="margin-bottom: 16px; color:#cbd5e1;"></p>');

  return html;
};

function App() {
  const [activeTab, setActiveTab] = useState('playground'); // playground, crawler, agent, history, settings
  const [theme, setTheme] = useState(() => localStorage.getItem('studio_theme') || 'rose');

  const [config, setConfig] = useState({
    anyparser_api_key_configured: false,
    anyparser_api_key_masked: 'Not Configured',
    anyparser_api_url: 'https://api.anyparser.com',
    openai_api_key_configured: false,
    openai_api_key_masked: 'Not Configured',
    gemini_api_key_configured: false,
    gemini_api_key_masked: 'Not Configured',
    anthropic_api_key_configured: false,
    anthropic_api_key_masked: 'Not Configured',
    llama_cloud_api_key_configured: false,
    llama_cloud_api_key_masked: 'Not Configured',
    ollama_host: 'http://localhost:11434',
    ollama_model: 'llama3.2-vision',
    simulation_mode: true,
    env_file_exists: false
  });

  // API Config inputs
  const [apiInputs, setApiInputs] = useState({
    anyparser_api_key: '',
    anyparser_api_url: 'https://api.anyparser.com',
    openai_api_key: '',
    gemini_api_key: '',
    anthropic_api_key: '',
    llama_cloud_api_key: '',
    ollama_host: 'http://localhost:11434',
    ollama_model: 'llama3.2-vision'
  });

  // --- Document Parser states ---
  const [fileToParse, setFileToParse] = useState(null);
  const [parseSettings, setParseSettings] = useState({
    format: 'markdown',
    model: 'llamaparse',
    image: false,
    table: false,
    encoding: 'utf-8',
  });
  const [parseLoading, setParseLoading] = useState(false);
  const [parseResult, setParseResult] = useState('');
  const [parseResultTab, setParseResultTab] = useState('preview');

  // --- Web Crawler states ---
  const [crawlUrl, setCrawlUrl] = useState('https://anyparser.com/docs');
  const [crawlSettings, setCrawlSettings] = useState({
    format: 'markdown',
    max_depth: 2,
    max_executions: 5,
    strategy: 'LIFO',
    traversal_scope: 'subtree',
  });
  const [crawlLoading, setCrawlLoading] = useState(false);
  const [crawlResult, setCrawlResult] = useState('');

  // --- CrewAI Agent states ---
  const [agentMode, setAgentMode] = useState('single'); // single, multi
  const [agentForm, setAgentForm] = useState({
    role: 'Technical Research Analyst',
    goal: 'Examine documents, extract code syntax, and index key architecture guidelines.',
    backstory: 'An meticulous AI DevOps agent specialized in technical reverse engineering, multi-lingual parsing, and API schema mapping.',
    task: 'Analyze the uploaded PDF manual and compare its specifications with the live webpage content.',
    tools: ['file_read', 'crawler'],
    llm_provider: 'openai',
    target_url: 'https://anyparser.com/docs',
  });
  const [agentFile, setAgentFile] = useState(null);
  
  // --- Multi-Agent states ---
  const [agents, setAgents] = useState([
    {
      id: 'agent_1',
      role: 'System Architect',
      goal: 'Examine the system structure manuals and outline core endpoints.',
      backstory: 'An analytical agent experienced in system design, mapping databases, and architecture analysis.',
      tools: ['file_read'],
      target_url: 'https://anyparser.com/docs',
      target_file: null,
      filename: ''
    },
    {
      id: 'agent_2',
      role: 'Documentation Auditor',
      goal: 'Verify if local endpoints extracted align with online published specs.',
      backstory: 'A technical researcher specialized in crawl mappings, validating online documentations and SDK release trees.',
      tools: ['crawler'],
      target_url: 'https://anyparser.com/docs',
      target_file: null,
      filename: ''
    }
  ]);

  const [tasks, setTasks] = useState([
    {
      id: 'task_1',
      description: 'Read the uploaded system design document and identify target REST API routes.',
      agent_index: 0,
      expected_output: 'Markdown table containing path mappings and HTTP verbs'
    },
    {
      id: 'task_2',
      description: 'Verify route definitions against live crawled docs on website and report discrepancies.',
      agent_index: 1,
      expected_output: 'Comprehensive audit log detailing matching routes and deprecated fields'
    }
  ]);

  const [agentRunning, setAgentRunning] = useState(false);
  const [agentLogs, setAgentLogs] = useState([]);
  const [agentResult, setAgentResult] = useState('');
  const terminalBottomRef = useRef(null);

  // --- Run History states ---
  const [historyList, setHistoryList] = useState([]);
  const [selectedHistoryItem, setSelectedHistoryItem] = useState(null);

  // Load backend configurations
  const fetchConfig = async () => {
    try {
      const res = await fetch('http://127.0.0.1:8000/api/config');
      const data = await res.json();
      setConfig(data);
      setApiInputs(prev => ({
        ...prev,
        anyparser_api_url: data.anyparser_api_url || 'https://api.anyparser.com',
        ollama_host: data.ollama_host || 'http://localhost:11434',
        ollama_model: data.ollama_model || 'llama3.2-vision'
      }));
    } catch (err) {
      console.error('Failed to load backend config:', err);
    }
  };

  // Load history runs
  const fetchHistory = async () => {
    try {
      const res = await fetch('http://127.0.0.1:8000/api/history');
      const data = await res.json();
      setHistoryList(data);
    } catch (err) {
      console.error('Failed to load run history:', err);
    }
  };

  useEffect(() => {
    fetchConfig();
    fetchHistory();
  }, []);

  useEffect(() => {
    if (terminalBottomRef.current) {
      terminalBottomRef.current.scrollIntoView({ behavior: 'smooth' });
    }
  }, [agentLogs]);

  // Apply Theme class on top level container
  const handleThemeChange = (newTheme) => {
    setTheme(newTheme);
    localStorage.setItem('studio_theme', newTheme);
  };

  // Save API Configurations
  const handleSaveConfig = async (e) => {
    e.preventDefault();
    try {
      const res = await fetch('http://127.0.0.1:8000/api/config', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(apiInputs),
      });
      const data = await res.json();
      if (data.status === 'success') {
        alert('Configuration saved successfully!');
        fetchConfig();
      }
    } catch (err) {
      alert('Error updating configuration backend.');
    }
  };

  // Clear runs history
  const handleClearHistory = async () => {
    if (!confirm('Are you sure you want to clear all history runs?')) return;
    try {
      await fetch('http://127.0.0.1:8000/api/history/clear', { method: 'POST' });
      setHistoryList([]);
      setSelectedHistoryItem(null);
    } catch (err) {
      alert('Error clearing history database.');
    }
  };

  // --- Document upload trigger ---
  const fileInputRef = useRef(null);
  const handleFileChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      setFileToParse(e.target.files[0]);
    }
  };

  const handleParseSubmit = async () => {
    if (!fileToParse) return;
    setParseLoading(true);
    setParseResult('');

    const formData = new FormData();
    formData.append('file', fileToParse);
    formData.append('format', parseSettings.format);
    formData.append('model', parseSettings.model);
    formData.append('image', parseSettings.image);
    formData.append('table', parseSettings.table);
    formData.append('encoding', parseSettings.encoding);
    formData.append('simulation', config.simulation_mode);

    try {
      const res = await fetch('http://127.0.0.1:8000/api/parse/file', {
        method: 'POST',
        body: formData,
      });
      const data = await res.json();
      if (data.status === 'success') {
        setParseResult(data.result);
        fetchHistory(); // Refresh history
      } else {
        setParseResult(`Error: ${data.detail || 'Failed parsing file'}`);
      }
    } catch (err) {
      setParseResult(`Error connecting to parser server: ${err.message}`);
    } finally {
      setParseLoading(false);
    }
  };

  // --- Web Crawl Trigger ---
  const handleCrawlSubmit = async () => {
    if (!crawlUrl) return;
    setCrawlLoading(true);
    setCrawlResult('');

    try {
      const res = await fetch('http://127.0.0.1:8000/api/parse/crawl', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          url: crawlUrl,
          ...crawlSettings,
        }),
      });
      const data = await res.json();
      if (data.status === 'success') {
        setCrawlResult(data.result);
        fetchHistory(); // Refresh history
      } else {
        setCrawlResult(`Error: ${data.detail || 'Crawl failed'}`);
      }
    } catch (err) {
      setCrawlResult(`Error crawling: ${err.message}`);
    } finally {
      setCrawlLoading(false);
    }
  };

  // --- Single Agent execution trigger ---
  const handleAgentSubmit = async () => {
    setAgentRunning(true);
    setAgentLogs(['[Orchestrator] Initiating CrewAI sandbox environment...']);
    setAgentResult('');

    const formData = new FormData();
    formData.append('role', agentForm.role);
    formData.append('goal', agentForm.goal);
    formData.append('backstory', agentForm.backstory);
    formData.append('task', agentForm.task);
    formData.append('tools', JSON.stringify(agentForm.tools));
    formData.append('llm_provider', agentForm.llm_provider);
    if (agentForm.target_url) formData.append('target_url', agentForm.target_url);
    if (agentFile) formData.append('file', agentFile);

    try {
      const res = await fetch('http://127.0.0.1:8000/api/crewai/run', {
        method: 'POST',
        body: formData,
      });
      const data = await res.json();
      if (data.status === 'success') {
        const sessionId = data.session_id;
        const eventSource = new EventSource(`http://127.0.0.1:8000/api/crewai/logs/${sessionId}`);
        
        eventSource.onmessage = (event) => {
          const logItem = JSON.parse(event.data);
          setAgentLogs((prev) => [...prev, logItem.log]);
        };

        eventSource.onerror = async () => {
          eventSource.close();
          try {
            const finalRes = await fetch(`http://127.0.0.1:8000/api/crewai/result/${sessionId}`);
            const finalData = await finalRes.json();
            if (finalData.status === 'completed') {
              setAgentResult(finalData.result);
              fetchHistory(); // Refresh history
            } else {
              setAgentResult(`Agent exited with errors: ${finalData.error || 'Unknown error'}`);
            }
          } catch (err) {
            setAgentResult(`Failed fetching agent results.`);
          } finally {
            setAgentRunning(false);
          }
        };
      } else {
        setAgentLogs((prev) => [...prev, `[ERROR] Failed to start agent: ${data.detail}`]);
        setAgentRunning(false);
      }
    } catch (err) {
      setAgentLogs((prev) => [...prev, `[ERROR] Connection error: ${err.message}`]);
      setAgentRunning(false);
    }
  };

  // --- Multi-Agent execution trigger ---
  const handleMultiAgentSubmit = async () => {
    setAgentRunning(true);
    setAgentLogs(['[Orchestrator] Spawning multi-agent CrewAI orchestration...']);
    setAgentResult('');

    const payload = {
      agents: agents.map(a => ({
        role: a.role,
        goal: a.goal,
        backstory: a.backstory,
        tools: a.tools,
        target_url: a.target_url || null,
        target_file: a.target_file || null
      })),
      tasks: tasks.map(t => ({
        description: t.description,
        agent_index: parseInt(t.agent_index),
        expected_output: t.expected_output
      })),
      llm_provider: agentForm.llm_provider
    };

    try {
      const res = await fetch('http://127.0.0.1:8000/api/crewai/run_multi', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
      const data = await res.json();
      if (data.status === 'success') {
        const sessionId = data.session_id;
        const eventSource = new EventSource(`http://127.0.0.1:8000/api/crewai/logs/${sessionId}`);
        
        eventSource.onmessage = (event) => {
          const logItem = JSON.parse(event.data);
          setAgentLogs((prev) => [...prev, logItem.log]);
        };

        eventSource.onerror = async () => {
          eventSource.close();
          try {
            const finalRes = await fetch(`http://127.0.0.1:8000/api/crewai/result/${sessionId}`);
            const finalData = await finalRes.json();
            if (finalData.status === 'completed') {
              setAgentResult(finalData.result);
              fetchHistory(); // Refresh history
            } else {
              setAgentResult(`Multi-agent crew exited with errors: ${finalData.error || 'Unknown error'}`);
            }
          } catch (err) {
            setAgentResult(`Failed fetching agent results.`);
          } finally {
            setAgentRunning(false);
          }
        };
      } else {
        setAgentLogs((prev) => [...prev, `[ERROR] Failed to start multi-agent crew: ${data.detail}`]);
        setAgentRunning(false);
      }
    } catch (err) {
      setAgentLogs((prev) => [...prev, `[ERROR] Connection error: ${err.message}`]);
      setAgentRunning(false);
    }
  };

  const handleAgentClick = () => {
    if (agentMode === 'single') {
      handleAgentSubmit();
    } else {
      handleMultiAgentSubmit();
    }
  };

  // Handle live uploading of file inside multi-agent list dynamically
  const handleAgentFileChange = async (index, file) => {
    const formData = new FormData();
    formData.append('file', file);
    try {
      const res = await fetch('http://127.0.0.1:8000/api/upload', {
        method: 'POST',
        body: formData
      });
      const data = await res.json();
      if (data.status === 'success') {
        const updatedAgents = [...agents];
        updatedAgents[index].target_file = data.file_path;
        updatedAgents[index].filename = file.name;
        setAgents(updatedAgents);
      }
    } catch (err) {
      alert('Failed uploading file for agent: ' + err.message);
    }
  };

  // Colorize CrewAI logs
  const getLogClass = (log) => {
    if (log.includes('[Thought]')) return 'terminal-log-row thought';
    if (log.includes('Calling Tool') || log.includes('Tool Output')) return 'terminal-log-row tool';
    if (log.includes('[ERROR]')) return 'terminal-log-row error';
    if (log.includes('[Step') || log.includes('[Orchestrator]')) return 'terminal-log-row system';
    return 'terminal-log-row success';
  };

  // Copy to clipboard
  const handleCopyClipboard = (text) => {
    navigator.clipboard.writeText(text);
    alert('Copied to clipboard!');
  };

  // Download parsed file
  const handleDownloadFile = (text, filename) => {
    const element = document.createElement("a");
    const file = new Blob([text], {type: 'text/plain'});
    element.href = URL.createObjectURL(file);
    element.download = filename;
    document.body.appendChild(element);
    element.click();
    document.body.removeChild(element);
  };

  // Manage Multi-Agents list
  const addAgent = () => {
    const newId = `agent_${Date.now()}`;
    setAgents([...agents, {
      id: newId,
      role: 'Research Assistant',
      goal: 'Gather data and summarize core findings.',
      backstory: 'A technical researcher specialized in synthesizing structured information.',
      tools: [],
      target_url: 'https://anyparser.com/docs',
      target_file: null,
      filename: ''
    }]);
  };

  const removeAgent = (index) => {
    if (agents.length <= 1) {
      alert('Must configure at least 1 agent.');
      return;
    }
    const updated = agents.filter((_, i) => i !== index);
    setAgents(updated);
  };

  // Manage Tasks list
  const addTask = () => {
    const newId = `task_${Date.now()}`;
    setTasks([...tasks, {
      id: newId,
      description: 'Review previous agent outputs and edit layouts.',
      agent_index: 0,
      expected_output: 'Clean compiled markdown file'
    }]);
  };

  const removeTask = (index) => {
    if (tasks.length <= 1) {
      alert('Must configure at least 1 task.');
      return;
    }
    const updated = tasks.filter((_, i) => i !== index);
    setTasks(updated);
  };

  return (
    <div className={`app-container theme-${theme}`}>
      {/* Premium Sidebar */}
      <aside className="sidebar">
        <div className="logo-container">
          <div className="logo-icon">A</div>
          <div className="logo-text">Anyparser</div>
        </div>

        <nav className="sidebar-nav">
          <button 
            id="nav-playground"
            className={`nav-item ${activeTab === 'playground' ? 'active' : ''}`}
            onClick={() => setActiveTab('playground')}
          >
            <span className="nav-icon"><Icons.Document /></span>
            Document Playground
          </button>
          <button 
            id="nav-crawler"
            className={`nav-item ${activeTab === 'crawler' ? 'active' : ''}`}
            onClick={() => setActiveTab('crawler')}
          >
            <span className="nav-icon"><Icons.Globe /></span>
            Web Crawler
          </button>
          <button 
            id="nav-agent"
            className={`nav-item ${activeTab === 'agent' ? 'active' : ''}`}
            onClick={() => setActiveTab('agent')}
          >
            <span className="nav-icon"><Icons.Cpu /></span>
            CrewAI Agentic
          </button>
          <button 
            id="nav-history"
            className={`nav-item ${activeTab === 'history' ? 'active' : ''}`}
            onClick={() => { setActiveTab('history'); fetchHistory(); }}
          >
            <span className="nav-icon"><Icons.History /></span>
            Runs History
          </button>
          <button 
            id="nav-settings"
            className={`nav-item ${activeTab === 'settings' ? 'active' : ''}`}
            onClick={() => setActiveTab('settings')}
          >
            <span className="nav-icon"><Icons.Settings /></span>
            Settings
          </button>
        </nav>

        <div className="sidebar-footer">
          <div className="api-status">
            <div className={`status-dot ${config.simulation_mode ? 'simulating' : 'active'}`} />
            <span>
              {config.simulation_mode ? 'Simulation Mode' : 'Connected'}
            </span>
          </div>
        </div>
      </aside>

      {/* Main Content Workspace */}
      <main className="main-content">
        
        {/* Dynamic header depending on tab */}
        <header className="page-header">
          <div className="header-title-section">
            <h1 className="header-title">
              {activeTab === 'playground' && 'Document Extractor Playground'}
              {activeTab === 'crawler' && 'High-Performance Web Crawler'}
              {activeTab === 'agent' && (agentMode === 'single' ? 'CrewAI Agent Orchestrator' : 'CrewAI Multi-Agent Pipeline')}
              {activeTab === 'history' && 'Studio Runs History'}
              {activeTab === 'settings' && 'Platform Settings'}
            </h1>
            <p className="header-subtitle">
              {activeTab === 'playground' && 'Parse PDFs, images, and Word docs with advanced multi-modal OCR'}
              {activeTab === 'crawler' && 'Traverse sitemaps and extract clean markdown respecting robot policies'}
              {activeTab === 'agent' && 'Bind Anyparser tools with real-time reasoning agents and LLMs'}
              {activeTab === 'history' && 'Inspect previously completed parses, crawls, and agent workflows'}
              {activeTab === 'settings' && 'Configure API keys, endpoints, and visuals safely'}
            </p>
          </div>
        </header>

        {/* Global Simulation warning banner */}
        {config.simulation_mode && (
          <div className="simulation-banner" id="sim-warning-banner">
            <div className="sim-banner-content">
              <span className="sim-icon">✨</span>
              <div className="sim-text">
                <h4>Running in Simulation Mode</h4>
                <p>Features are running simulated mocks. Add your Anyparser API key in settings to unlock real multi-modal parsing.</p>
              </div>
            </div>
            <button className="sim-btn" onClick={() => setActiveTab('settings')}>Configure Credentials</button>
          </div>
        )}

        {/* --- Tab 1: Document Playground --- */}
        {activeTab === 'playground' && (
          <div className="dashboard-grid">
            
            {/* Left Options Controls */}
            <div className="panel-card">
              <h3 className="panel-title">Parsing Options</h3>
              
              <div className="form-group">
                <label className="form-label">Upload Document</label>
                {!fileToParse ? (
                  <div className="upload-zone" onClick={() => fileInputRef.current.click()}>
                    <span className="upload-icon"><Icons.Upload /></span>
                    <span className="upload-primary-text">Drag & drop document</span>
                    <span className="upload-secondary-text">PDF, DOCX, PNG, JPG, JPEG</span>
                    <input 
                      type="file" 
                      ref={fileInputRef} 
                      style={{ display: 'none' }} 
                      onChange={handleFileChange}
                      accept=".pdf,.docx,.png,.jpg,.jpeg"
                    />
                  </div>
                ) : (
                  <div className="selected-file-card">
                    <div className="file-info">
                      <span className="file-ext-icon">{fileToParse.name.split('.').pop()}</span>
                      <span className="file-name">{fileToParse.name}</span>
                    </div>
                    <button className="remove-file-btn" onClick={() => setFileToParse(null)}>×</button>
                  </div>
                )}
              </div>

              <div className="form-group">
                <label className="form-label">Extraction Engine</label>
                <select 
                  className="form-select"
                  value={parseSettings.model}
                  onChange={(e) => setParseSettings({...parseSettings, model: e.target.value})}
                >
                  <option value="llamaparse">LlamaParse (Premium Cloud LLM-Powered)</option>
                  <option value="docling">IBM Docling (Local Structure Preservation)</option>
                  <option value="ollama">Ollama Parse (Local Vision/Text LLM)</option>
                  <option value="text">Anyparser Text (Fast Document parser)</option>
                  <option value="ocr">Anyparser OCR (High-Accuracy Image text recovery)</option>
                  <option value="vlm">Anyparser VLM (Multi-modal Vision LLM processor)</option>
                  <option value="lam">Anyparser LAM (Layout-Aware multimodal mapping)</option>
                </select>
              </div>

              <div className="form-group">
                <label className="form-label">Output Layout Format</label>
                <select 
                  className="form-select"
                  value={parseSettings.format}
                  onChange={(e) => setParseSettings({...parseSettings, format: e.target.value})}
                >
                  <option value="markdown">Markdown (.md)</option>
                  <option value="json">Structured JSON (.json)</option>
                  <option value="html">Rendered HTML (.html)</option>
                </select>
              </div>

              <div className="form-group">
                <label className="form-label">Extraction Enhancements</label>
                <div className="form-toggle-grid">
                  <div 
                    className={`toggle-card ${parseSettings.table ? 'active' : ''}`}
                    onClick={() => setParseSettings({...parseSettings, table: !parseSettings.table})}
                  >
                    <span>Extract Tables</span>
                    <div className="toggle-indicator">{parseSettings.table ? <Icons.Check /> : ''}</div>
                  </div>
                  
                  <div 
                    className={`toggle-card ${parseSettings.image ? 'active' : ''}`}
                    onClick={() => setParseSettings({...parseSettings, image: !parseSettings.image})}
                  >
                    <span>Extract Images</span>
                    <div className="toggle-indicator">{parseSettings.image ? <Icons.Check /> : ''}</div>
                  </div>
                </div>
              </div>

              <button 
                id="btn-parse-document"
                className="btn-primary" 
                onClick={handleParseSubmit}
                disabled={!fileToParse || parseLoading}
              >
                {parseLoading ? 'Parsing...' : 'Extract Document'}
              </button>
            </div>

            {/* Right Display Canvas */}
            <div className="display-card">
              <div className="display-header">
                <div className="display-tabs">
                  <button 
                    className={`tab-btn ${parseResultTab === 'preview' ? 'active' : ''}`}
                    onClick={() => setParseResultTab('preview')}
                  >
                    Render Preview
                  </button>
                  <button 
                    className={`tab-btn ${parseResultTab === 'raw' ? 'active' : ''}`}
                    onClick={() => setParseResultTab('raw')}
                  >
                    Raw Output Source
                  </button>
                </div>
                
                {parseResult && (
                  <div className="display-actions">
                    <button className="action-icon-btn" title="Copy to clipboard" onClick={() => handleCopyClipboard(parseResult)}>
                      <Icons.Copy />
                    </button>
                    <button className="action-icon-btn" title="Download output file" onClick={() => handleDownloadFile(parseResult, `anyparser_output.${parseSettings.format === 'json' ? 'json' : parseSettings.format === 'html' ? 'html' : 'md'}`)}>
                      <Icons.Download />
                    </button>
                  </div>
                )}
              </div>

              <div className="display-body">
                {parseLoading && (
                  <div className="loader-overlay">
                    <div className="spinner" />
                    <p className="loader-text">Executing Anyparser Extraction Engine...</p>
                    <p className="loader-sub">Structuring content, mapping coordinates, and formatting layouts</p>
                  </div>
                )}

                {!parseLoading && !parseResult && (
                  <div className="empty-state">
                    <span className="empty-state-icon">📄</span>
                    <h3>No Document Loaded Yet</h3>
                    <p>Select your parsing model, upload a file, and click Extract Document to preview output.</p>
                  </div>
                )}

                {!parseLoading && parseResult && (
                  <>
                    {parseResultTab === 'preview' ? (
                      parseSettings.format === 'json' ? (
                        <pre className="json-view-container">{parseResult}</pre>
                      ) : parseSettings.format === 'html' ? (
                        <iframe className="html-view-iframe" srcDoc={parseResult} title="HTML Preview" />
                      ) : (
                        <div 
                          className="markdown-renderer"
                          dangerouslySetInnerHTML={{ __html: renderMarkdown(parseResult) }} 
                        />
                      )
                    ) : (
                      <pre className="json-view-container" style={{ color: '#a5f3fc' }}>{parseResult}</pre>
                    )}
                  </>
                )}
              </div>
            </div>

          </div>
        )}

        {/* --- Tab 2: Web Crawler --- */}
        {activeTab === 'crawler' && (
          <div className="dashboard-grid">
            
            {/* Left Options Controls */}
            <div className="panel-card">
              <h3 className="panel-title">Crawler Configuration</h3>

              <div className="form-group">
                <label className="form-label">Seed Url to Crawl</label>
                <input 
                  type="text"
                  className="form-input"
                  value={crawlUrl}
                  onChange={(e) => setCrawlUrl(e.target.value)}
                  placeholder="https://example.com/docs"
                />
              </div>

              <div className="form-group">
                <label className="form-label">Strategy</label>
                <select 
                  className="form-select"
                  value={crawlSettings.strategy}
                  onChange={(e) => setCrawlSettings({...crawlSettings, strategy: e.target.value})}
                >
                  <option value="LIFO">LIFO (Stack - Depth First)</option>
                  <option value="FIFO">FIFO (Queue - Breadth First)</option>
                </select>
              </div>

              <div className="form-group">
                <label className="form-label">Traversal Scope</label>
                <select 
                  className="form-select"
                  value={crawlSettings.traversal_scope}
                  onChange={(e) => setCrawlSettings({...crawlSettings, traversal_scope: e.target.value})}
                >
                  <option value="subtree">Subtree (Restrict to current path prefix)</option>
                  <option value="domain">Domain (Crawl complete domain)</option>
                </select>
              </div>

              <div className="range-slider-container">
                <div className="slider-labels">
                  <span className="form-label">Max Depth</span>
                  <span>{crawlSettings.max_depth} levels</span>
                </div>
                <input 
                  type="range" 
                  min="1" 
                  max="10"
                  className="form-range" 
                  value={crawlSettings.max_depth}
                  onChange={(e) => setCrawlSettings({...crawlSettings, max_depth: parseInt(e.target.value)})}
                />
              </div>

              <div className="range-slider-container">
                <div className="slider-labels">
                  <span className="form-label">Max Pages Limit</span>
                  <span>{crawlSettings.max_executions} pages</span>
                </div>
                <input 
                  type="range" 
                  min="1" 
                  max="50"
                  className="form-range" 
                  value={crawlSettings.max_executions}
                  onChange={(e) => setCrawlSettings({...crawlSettings, max_executions: parseInt(e.target.value)})}
                />
              </div>

              <button 
                id="btn-crawl"
                className="btn-primary" 
                onClick={handleCrawlSubmit}
                disabled={!crawlUrl || crawlLoading}
              >
                {crawlLoading ? 'Crawling...' : 'Initiate Web Crawl'}
              </button>
            </div>

            {/* Right Display Canvas */}
            <div className="display-card">
              <div className="display-header">
                <div className="display-tabs">
                  <button className="tab-btn active">Crawled Markdown Preview</button>
                </div>
                
                {crawlResult && (
                  <div className="display-actions">
                    <button className="action-icon-btn" title="Copy to clipboard" onClick={() => handleCopyClipboard(crawlResult)}>
                      <Icons.Copy />
                    </button>
                    <button className="action-icon-btn" title="Download output file" onClick={() => handleDownloadFile(crawlResult, 'crawler_output.md')}>
                      <Icons.Download />
                    </button>
                  </div>
                )}
              </div>

              <div className="display-body">
                {crawlLoading && (
                  <div className="loader-overlay">
                    <div className="spinner" />
                    <p className="loader-text">Crawler actively traversing and index scraping...</p>
                    <p className="loader-sub">Respecting robots.txt, fetching HTML DOM structures and rendering markdowns</p>
                  </div>
                )}

                {!crawlLoading && !crawlResult && (
                  <div className="empty-state">
                    <span className="empty-state-icon">🌐</span>
                    <h3>No Site Crawled Yet</h3>
                    <p>Configure depth settings and click Crawl to traverse documentation sites cleanly.</p>
                  </div>
                )}

                {!crawlLoading && crawlResult && (
                  <div 
                    className="markdown-renderer"
                    dangerouslySetInnerHTML={{ __html: renderMarkdown(crawlResult) }} 
                  />
                )}
              </div>
            </div>

          </div>
        )}

        {/* --- Tab 3: Agentic CrewAI Playground --- */}
        {activeTab === 'agent' && (
          <div className="agent-grid">
            
            {/* Left Agent Settings */}
            <div className="panel-card">
              <h3 className="panel-title">
                Orchestration Setup
              </h3>

              {/* Toggle Agent Mode */}
              <div className="mode-toggle">
                <button 
                  className={`mode-btn ${agentMode === 'single' ? 'active' : ''}`}
                  onClick={() => setAgentMode('single')}
                >
                  Single Agent
                </button>
                <button 
                  className={`mode-btn ${agentMode === 'multi' ? 'active' : ''}`}
                  onClick={() => setAgentMode('multi')}
                >
                  Multi-Agent Crew
                </button>
              </div>

              <div className="form-group">
                <label className="form-label">LLM Core Provider</label>
                <select 
                  className="form-select"
                  value={agentForm.llm_provider}
                  onChange={(e) => setAgentForm({...agentForm, llm_provider: e.target.value})}
                >
                  <option value="simulation">Anyparser AI Simulator (Instant / Keys Free)</option>
                  <option value="openai">OpenAI GPT-4o (Key Required)</option>
                  <option value="gemini">Gemini 1.5 Pro (Key Required)</option>
                  <option value="anthropic">Anthropic Claude 3.5 Sonnet (Key Required)</option>
                </select>
              </div>

              {/* Single Agent Form Fields */}
              {agentMode === 'single' && (
                <>
                  <div className="form-group">
                    <label className="form-label">Agent Role</label>
                    <input 
                      type="text" 
                      className="form-input"
                      value={agentForm.role}
                      onChange={(e) => setAgentForm({...agentForm, role: e.target.value})}
                    />
                  </div>

                  <div className="form-group">
                    <label className="form-label">Goal / Objective</label>
                    <textarea 
                      className="form-textarea" 
                      rows="2"
                      value={agentForm.goal}
                      onChange={(e) => setAgentForm({...agentForm, goal: e.target.value})}
                    />
                  </div>

                  <div className="form-group">
                    <label className="form-label">Backstory / Context</label>
                    <textarea 
                      className="form-textarea" 
                      rows="2"
                      value={agentForm.backstory}
                      onChange={(e) => setAgentForm({...agentForm, backstory: e.target.value})}
                    />
                  </div>

                  <div className="form-group">
                    <label className="form-label">Equipped Document Analysis Tools</label>
                    <div className="tools-selector-grid">
                      <div 
                        className={`tool-checkbox ${agentForm.tools.includes('llamaparse') ? 'active' : ''}`}
                        onClick={() => {
                          const tools = agentForm.tools.includes('llamaparse')
                            ? agentForm.tools.filter(t => t !== 'llamaparse')
                            : [...agentForm.tools, 'llamaparse'];
                          setAgentForm({...agentForm, tools});
                        }}
                      >
                        <div className="tool-checkbox-indicator">{agentForm.tools.includes('llamaparse') ? <Icons.Check /> : ''}</div>
                        <div className="tool-meta">
                          <span className="tool-name">LlamaParseTool</span>
                          <span className="tool-desc">Layout-aware Cloud Markdown parsing</span>
                        </div>
                      </div>

                      <div 
                        className={`tool-checkbox ${agentForm.tools.includes('docling') ? 'active' : ''}`}
                        onClick={() => {
                          const tools = agentForm.tools.includes('docling')
                            ? agentForm.tools.filter(t => t !== 'docling')
                            : [...agentForm.tools, 'docling'];
                          setAgentForm({...agentForm, tools});
                        }}
                      >
                        <div className="tool-checkbox-indicator">{agentForm.tools.includes('docling') ? <Icons.Check /> : ''}</div>
                        <div className="tool-meta">
                          <span className="tool-name">DoclingTool</span>
                          <span className="tool-desc">IBM local layout & table parser</span>
                        </div>
                      </div>

                      <div 
                        className={`tool-checkbox ${agentForm.tools.includes('crawler') ? 'active' : ''}`}
                        onClick={() => {
                          const tools = agentForm.tools.includes('crawler')
                            ? agentForm.tools.filter(t => t !== 'crawler')
                            : [...agentForm.tools, 'crawler'];
                          setAgentForm({...agentForm, tools});
                        }}
                      >
                        <div className="tool-checkbox-indicator">{agentForm.tools.includes('crawler') ? <Icons.Check /> : ''}</div>
                        <div className="tool-meta">
                          <span className="tool-name">AnyparserCrawlerTool</span>
                          <span className="tool-desc">Crawl online documentations</span>
                        </div>
                      </div>

                      <div 
                        className={`tool-checkbox ${agentForm.tools.includes('file_read') ? 'active' : ''}`}
                        onClick={() => {
                          const tools = agentForm.tools.includes('file_read')
                            ? agentForm.tools.filter(t => t !== 'file_read')
                            : [...agentForm.tools, 'file_read'];
                          setAgentForm({...agentForm, tools});
                        }}
                      >
                        <div className="tool-checkbox-indicator">{agentForm.tools.includes('file_read') ? <Icons.Check /> : ''}</div>
                        <div className="tool-meta">
                          <span className="tool-name">FileReadTool</span>
                          <span className="tool-desc">Extract texts & visuals from local files</span>
                        </div>
                      </div>

                      <div 
                        className={`tool-checkbox ${agentForm.tools.includes('ocr') ? 'active' : ''}`}
                        onClick={() => {
                          const tools = agentForm.tools.includes('ocr')
                            ? agentForm.tools.filter(t => t !== 'ocr')
                            : [...agentForm.tools, 'ocr'];
                          setAgentForm({...agentForm, tools});
                        }}
                      >
                        <div className="tool-checkbox-indicator">{agentForm.tools.includes('ocr') ? <Icons.Check /> : ''}</div>
                        <div className="tool-meta">
                          <span className="tool-name">AnyparserOCRTool</span>
                          <span className="tool-desc">OCR models for scanned docs & canvas</span>
                        </div>
                      </div>

                      <div 
                        className={`tool-checkbox ${agentForm.tools.includes('ollama') ? 'active' : ''}`}
                        onClick={() => {
                          const tools = agentForm.tools.includes('ollama')
                            ? agentForm.tools.filter(t => t !== 'ollama')
                            : [...agentForm.tools, 'ollama'];
                          setAgentForm({...agentForm, tools});
                        }}
                      >
                        <div className="tool-checkbox-indicator">{agentForm.tools.includes('ollama') ? <Icons.Check /> : ''}</div>
                        <div className="tool-meta">
                          <span className="tool-name">OllamaParseTool</span>
                          <span className="tool-desc">Local vision/text document parsing tool</span>
                        </div>
                      </div>
                    </div>
                  </div>

                  {agentForm.tools.includes('crawler') && (
                    <div className="form-group">
                      <label className="form-label">Crawler Binding URL</label>
                      <input 
                        type="text" 
                        className="form-input" 
                        value={agentForm.target_url}
                        onChange={(e) => setAgentForm({...agentForm, target_url: e.target.value})}
                      />
                    </div>
                  )}

                  {(agentForm.tools.includes('file_read') || agentForm.tools.includes('ocr') || agentForm.tools.includes('llamaparse') || agentForm.tools.includes('docling') || agentForm.tools.includes('ollama')) && (
                    <div className="form-group">
                      <label className="form-label">Binding Document Upload</label>
                      {!agentFile ? (
                        <div className="upload-zone" onClick={() => fileInputRef.current.click()}>
                          <span className="upload-icon" style={{ fontSize: 24 }}><Icons.Upload /></span>
                          <span className="upload-primary-text" style={{ fontSize: 12 }}>Upload PDF or Image</span>
                          <input 
                            type="file" 
                            ref={fileInputRef} 
                            style={{ display: 'none' }} 
                            onChange={(e) => {
                              if(e.target.files && e.target.files[0]) setAgentFile(e.target.files[0]);
                            }}
                          />
                        </div>
                      ) : (
                        <div className="selected-file-card">
                          <div className="file-info">
                            <span className="file-name">{agentFile.name}</span>
                          </div>
                          <button className="remove-file-btn" onClick={() => setAgentFile(null)}>×</button>
                        </div>
                      )}
                    </div>
                  )}

                  <div className="form-group">
                    <label className="form-label">Orchestration Task</label>
                    <textarea 
                      className="form-textarea" 
                      rows="3"
                      value={agentForm.task}
                      onChange={(e) => setAgentForm({...agentForm, task: e.target.value})}
                    />
                  </div>
                </>
              )}

              {/* Multi-Agent Builder Fields */}
              {agentMode === 'multi' && (
                <>
                  <div className="form-group">
                    <label className="form-label" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                      Configure Agents ({agents.length})
                      <button className="sim-btn" style={{ padding: '4px 8px', fontSize: '10px' }} onClick={addAgent}>+ Add Agent</button>
                    </label>
                    <div className="multi-agent-builder">
                      {agents.map((agent, index) => (
                        <div key={agent.id} className="agent-builder-card">
                          <button className="remove-builder-btn" onClick={() => removeAgent(index)}>×</button>
                          
                          <div className="form-group">
                            <label className="form-label" style={{ fontSize: '10px' }}>Agent #{index + 1} Role</label>
                            <input 
                              type="text" 
                              className="form-input" 
                              style={{ padding: '8px 10px' }}
                              value={agent.role}
                              onChange={(e) => {
                                const updated = [...agents];
                                updated[index].role = e.target.value;
                                setAgents(updated);
                              }}
                            />
                          </div>

                          <div className="form-group">
                            <label className="form-label" style={{ fontSize: '10px' }}>Goal</label>
                            <textarea 
                              className="form-textarea" 
                              rows="1" 
                              style={{ padding: '8px 10px' }}
                              value={agent.goal}
                              onChange={(e) => {
                                const updated = [...agents];
                                updated[index].goal = e.target.value;
                                setAgents(updated);
                              }}
                            />
                          </div>

                          <div className="form-group">
                            <label className="form-label" style={{ fontSize: '10px' }}>Tools Equipped</label>
                            <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
                              {['crawler', 'file_read', 'ocr', 'llamaparse', 'docling', 'ollama'].map(tool => (
                                <button
                                  key={tool}
                                  className="sim-btn"
                                  style={{ 
                                    padding: '4px 8px', 
                                    fontSize: '9px',
                                    background: agent.tools.includes(tool) ? 'var(--accent)' : 'transparent',
                                    borderColor: agent.tools.includes(tool) ? 'var(--accent)' : 'var(--border-color)',
                                    color: agent.tools.includes(tool) ? '#fff' : 'var(--text-secondary)'
                                  }}
                                  onClick={() => {
                                    const updated = [...agents];
                                    if(updated[index].tools.includes(tool)) {
                                      updated[index].tools = updated[index].tools.filter(t => t !== tool);
                                    } else {
                                      updated[index].tools.push(tool);
                                    }
                                    setAgents(updated);
                                  }}
                                >
                                  {tool}
                                </button>
                              ))}
                            </div>
                          </div>

                          {agent.tools.includes('crawler') && (
                            <div className="form-group">
                              <label className="form-label" style={{ fontSize: '10px' }}>Crawl URL</label>
                              <input 
                                type="text" 
                                className="form-input" 
                                style={{ padding: '6px 8px', fontSize: '11px' }}
                                value={agent.target_url}
                                onChange={(e) => {
                                   const updated = [...agents];
                                   updated[index].target_url = e.target.value;
                                   setAgents(updated);
                                }}
                              />
                            </div>
                          )}

                          {(agent.tools.includes('file_read') || agent.tools.includes('ocr') || agent.tools.includes('llamaparse') || agent.tools.includes('docling') || agent.tools.includes('ollama')) && (
                            <div className="form-group">
                              <label className="form-label" style={{ fontSize: '10px' }}>Upload Document</label>
                              {agent.filename ? (
                                <div className="selected-file-card" style={{ padding: '6px 10px' }}>
                                  <span style={{ fontSize: '11px', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{agent.filename}</span>
                                  <button className="remove-file-btn" style={{ fontSize: '12px' }} onClick={() => {
                                    const updated = [...agents];
                                    updated[index].target_file = null;
                                    updated[index].filename = '';
                                    setAgents(updated);
                                  }}>×</button>
                                </div>
                              ) : (
                                <input 
                                  type="file" 
                                  onChange={(e) => {
                                    if (e.target.files && e.target.files[0]) {
                                      handleAgentFileChange(index, e.target.files[0]);
                                    }
                                  }}
                                  style={{ fontSize: '11px', color: 'var(--text-secondary)' }}
                                />
                              )}
                            </div>
                          )}
                        </div>
                      ))}
                    </div>
                  </div>

                  <div className="form-group">
                    <label className="form-label" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                      Configure Tasks ({tasks.length})
                      <button className="sim-btn" style={{ padding: '4px 8px', fontSize: '10px' }} onClick={addTask}>+ Add Task</button>
                    </label>
                    <div className="multi-agent-builder">
                      {tasks.map((task, index) => (
                        <div key={task.id} className="agent-builder-card">
                          <button className="remove-builder-btn" onClick={() => removeTask(index)}>×</button>

                          <div className="form-group">
                            <label className="form-label" style={{ fontSize: '10px' }}>Task #{index + 1} Description</label>
                            <textarea 
                              className="form-textarea" 
                              rows="2" 
                              style={{ padding: '8px 10px' }}
                              value={task.description}
                              onChange={(e) => {
                                const updated = [...tasks];
                                updated[index].description = e.target.value;
                                setTasks(updated);
                              }}
                            />
                          </div>

                          <div className="form-group">
                            <label className="form-label" style={{ fontSize: '10px' }}>Assignee Agent</label>
                            <select 
                              className="form-select" 
                              style={{ padding: '8px 10px' }}
                              value={task.agent_index}
                              onChange={(e) => {
                                const updated = [...tasks];
                                updated[index].agent_index = parseInt(e.target.value);
                                setTasks(updated);
                              }}
                            >
                              {agents.map((ag, aIdx) => (
                                <option key={ag.id} value={aIdx}>Agent #{aIdx + 1}: {ag.role}</option>
                              ))}
                            </select>
                          </div>

                          <div className="form-group">
                            <label className="form-label" style={{ fontSize: '10px' }}>Expected Output</label>
                            <input 
                              type="text" 
                              className="form-input" 
                              style={{ padding: '8px 10px' }}
                              value={task.expected_output}
                              onChange={(e) => {
                                const updated = [...tasks];
                                updated[index].expected_output = e.target.value;
                                setTasks(updated);
                              }}
                            />
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                </>
              )}

              <button 
                id="btn-run-agent"
                className="btn-primary"
                onClick={handleAgentClick}
                disabled={agentRunning}
              >
                {agentRunning ? 'Orchestration Active...' : (agentMode === 'single' ? 'Launch Single Agent' : 'Launch Multi-Agent Crew')}
              </button>
            </div>

            {/* Right Live Sandbox Monitor & Output */}
            <div style={{ display: 'flex', flexDirection: 'column', gap: '28px', width: '100%' }}>
              
              {/* Terminal Log Screen */}
              <div className="terminal-card">
                <div className="terminal-header">
                  <div className="terminal-buttons">
                    <div className="terminal-dot red" />
                    <div className="terminal-dot yellow" />
                    <div className="terminal-dot green" />
                  </div>
                  <div className="terminal-title">CREWAI AGENT ORCHESTRATION SHELL</div>
                  <div style={{ width: 48 }} />
                </div>
                
                <div className="terminal-body">
                  {agentLogs.length === 0 && (
                    <div className="terminal-log-row system">[Shell Idle] Launch agents to start the virtual environment sandbox and bind resources.</div>
                  )}
                  {agentLogs.map((log, idx) => (
                    <div key={idx} className={getLogClass(log)}>
                      {log}
                    </div>
                  ))}
                  <div ref={terminalBottomRef} />
                </div>
              </div>

              {/* Agent finalized markdown output */}
              <div className="display-card" style={{ minHeight: '300px' }}>
                <div className="display-header">
                  <h4 style={{ fontSize: '13px', textTransform: 'uppercase', letterSpacing: '0.05em' }}>Agent Finished Output Report</h4>
                  {agentResult && (
                    <button className="action-icon-btn" title="Copy report to clipboard" onClick={() => handleCopyClipboard(agentResult)}>
                      <Icons.Copy />
                    </button>
                  )}
                </div>
                <div className="display-body">
                  {!agentRunning && !agentResult && (
                    <div className="empty-state" style={{ height: '200px' }}>
                      <span className="empty-state-icon">🤖</span>
                      <h3>No Report Generated</h3>
                      <p>Once the CrewAI agent finishes its execution loops, the summarized Markdown findings will render here.</p>
                    </div>
                  )}
                  {agentRunning && (
                    <div className="loader-overlay" style={{ height: '200px' }}>
                      <div className="spinner" />
                      <p className="loader-text">Agent is thinking and processing results...</p>
                    </div>
                  )}
                  {!agentRunning && agentResult && (
                    <div 
                      className="markdown-renderer"
                      dangerouslySetInnerHTML={{ __html: renderMarkdown(agentResult) }} 
                    />
                  )}
                </div>
              </div>

            </div>

          </div>
        )}

        {/* --- Tab 4: Runs History --- */}
        {activeTab === 'history' && (
          <div className="history-container">
            {/* Left History items list */}
            <div className="panel-card" style={{ padding: '20px', gap: '16px' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderBottom: '1px solid var(--border-color)', paddingBottom: '12px' }}>
                <h3 style={{ fontSize: '15px' }}>Completed Studio Runs ({historyList.length})</h3>
                {historyList.length > 0 && (
                  <button className="sim-btn" style={{ color: 'var(--danger)', borderColor: 'rgba(239,68,68,0.2)' }} onClick={handleClearHistory}>
                    Clear Runs
                  </button>
                )}
              </div>
              
              <div className="history-list">
                {historyList.length === 0 ? (
                  <div style={{ padding: '40px 0', textALIGN: 'center', color: 'var(--text-muted)' }}>
                    <p style={{ fontSize: '13px' }}>No previous run logs saved. Run documents, crawls, or agents to persist metrics.</p>
                  </div>
                ) : (
                  historyList.map(item => (
                    <div 
                      key={item.id} 
                      className={`history-item ${selectedHistoryItem?.id === item.id ? 'active' : ''}`}
                      onClick={() => setSelectedHistoryItem(item)}
                    >
                      <div className="history-item-header">
                        <span className={`history-type-badge ${item.type}`}>
                          {item.type}
                        </span>
                        <span className="history-time">
                          {new Date(item.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                        </span>
                      </div>
                      <h4 className="history-summary">{item.summary}</h4>
                      <div className="history-item-footer">
                        <span className={`status-badge ${item.details?.simulated ? 'simulated' : 'completed'}`}>
                          {item.details?.simulated ? 'Simulated' : 'Live run'}
                        </span>
                      </div>
                    </div>
                  ))
                )}
              </div>
            </div>

            {/* Right Display Panel */}
            <div className="display-card history-detail-card">
              <div className="display-header">
                <h4 style={{ fontSize: '13px', textTransform: 'uppercase', letterSpacing: '0.05em' }}>History Log Inspect Panel</h4>
                {selectedHistoryItem && selectedHistoryItem.details?.result_snippet && (
                  <button 
                    className="action-icon-btn" 
                    title="Copy response" 
                    onClick={() => handleCopyClipboard(selectedHistoryItem.details.result_snippet)}
                  >
                    <Icons.Copy />
                  </button>
                )}
              </div>

              <div className="display-body">
                {!selectedHistoryItem ? (
                  <div className="empty-state">
                    <span className="empty-state-icon">🔍</span>
                    <h3>No Log Selected</h3>
                    <p>Select a completed execution run from the history tree on the left to inspect variables, settings, and output files.</p>
                  </div>
                ) : (
                  <div>
                    <h3 style={{ fontSize: '18px', marginBottom: '14px' }}>{selectedHistoryItem.summary}</h3>
                    
                    <div className="history-meta-section">
                      <div className="history-meta-item">
                        <span className="history-meta-label">Run Type</span>
                        <span className="history-meta-value" style={{ textTransform: 'capitalize' }}>{selectedHistoryItem.type}</span>
                      </div>
                      <div className="history-meta-item">
                        <span className="history-meta-label">Execution Time</span>
                        <span className="history-meta-value">{new Date(selectedHistoryItem.timestamp).toLocaleString()}</span>
                      </div>
                      <div className="history-meta-item">
                        <span className="history-meta-label">Engine Mode</span>
                        <span className="history-meta-value" style={{ color: selectedHistoryItem.details?.simulated ? 'var(--warning)' : 'var(--success)' }}>
                          {selectedHistoryItem.details?.simulated ? 'Simulated Run' : 'Live Run'}
                        </span>
                      </div>
                    </div>

                    <h4 className="form-label" style={{ marginBottom: '10px' }}>Parsed Content / Output Generated</h4>
                    <div 
                      className="markdown-renderer"
                      style={{ background: 'rgba(0,0,0,0.15)', padding: '20px', borderRadius: '8px', border: '1px solid var(--border-color)' }}
                      dangerouslySetInnerHTML={{ __html: renderMarkdown(selectedHistoryItem.details?.result_snippet || selectedHistoryItem.details?.result || 'No output details persisted.') }}
                    />
                  </div>
                )}
              </div>
            </div>

          </div>
        )}

        {/* --- Tab 5: Settings --- */}
        {activeTab === 'settings' && (
          <div className="settings-grid">
            
            <div className="panel-card settings-card">
              <div>
                <h3 className="panel-title" style={{ borderBottom: 'none', paddingBottom: '0' }}>API Keys Configuration</h3>
                <p className="card-desc" style={{ marginTop: '8px' }}>Store API credentials to securely communicate with live AI endpoints</p>
              </div>

              <form onSubmit={handleSaveConfig} style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
                <div className="form-group">
                  <label className="form-label">Anyparser API Key</label>
                  <input 
                    type="password" 
                    className="form-input" 
                    placeholder={config.anyparser_api_key_configured ? config.anyparser_api_key_masked : 'Enter ANYPARSER_API_KEY'}
                    value={apiInputs.anyparser_api_key}
                    onChange={(e) => setApiInputs({...apiInputs, anyparser_api_key: e.target.value})}
                  />
                </div>

                <div className="form-group">
                  <label className="form-label">Anyparser API Server Endpoint URL</label>
                  <input 
                    type="text" 
                    className="form-input" 
                    value={apiInputs.anyparser_api_url}
                    onChange={(e) => setApiInputs({...apiInputs, anyparser_api_url: e.target.value})}
                  />
                </div>

                <div className="form-group">
                  <label className="form-label">LlamaParse API Key (Llama Cloud API)</label>
                  <input 
                    type="password" 
                    className="form-input" 
                    placeholder={config.llama_cloud_api_key_configured ? config.llama_cloud_api_key_masked : 'Enter LLAMA_CLOUD_API_KEY'}
                    value={apiInputs.llama_cloud_api_key}
                    onChange={(e) => setApiInputs({...apiInputs, llama_cloud_api_key: e.target.value})}
                  />
                </div>

                <div className="form-group">
                  <label className="form-label">OpenAI API Key (For Live CrewAI Agents)</label>
                  <input 
                    type="password" 
                    className="form-input" 
                    placeholder={config.openai_api_key_configured ? config.openai_api_key_masked : 'Enter OPENAI_API_KEY'}
                    value={apiInputs.openai_api_key}
                    onChange={(e) => setApiInputs({...apiInputs, openai_api_key: e.target.value})}
                  />
                </div>

                <div className="form-group">
                  <label className="form-label">Gemini API Key (Alternate Live Agent Provider)</label>
                  <input 
                    type="password" 
                    className="form-input" 
                    placeholder={config.gemini_api_key_configured ? config.gemini_api_key_masked : 'Enter GEMINI_API_KEY'}
                    value={apiInputs.gemini_api_key}
                    onChange={(e) => setApiInputs({...apiInputs, gemini_api_key: e.target.value})}
                  />
                </div>

                <div className="form-group">
                  <label className="form-label">Anthropic API Key (Claude-3.5 Agent Core)</label>
                  <input 
                    type="password" 
                    className="form-input" 
                    placeholder={config.anthropic_api_key_configured ? config.anthropic_api_key_masked : 'Enter ANTHROPIC_API_KEY'}
                    value={apiInputs.anthropic_api_key}
                    onChange={(e) => setApiInputs({...apiInputs, anthropic_api_key: e.target.value})}
                  />
                </div>

                <div className="form-group">
                  <label className="form-label">Ollama Host URL (Local Parser)</label>
                  <input 
                    type="text" 
                    className="form-input" 
                    placeholder="http://localhost:11434"
                    value={apiInputs.ollama_host}
                    onChange={(e) => setApiInputs({...apiInputs, ollama_host: e.target.value})}
                  />
                </div>

                <div className="form-group">
                  <label className="form-label">Ollama Model Name (Local vision/text model)</label>
                  <input 
                    type="text" 
                    className="form-input" 
                    placeholder="llama3.2-vision"
                    value={apiInputs.ollama_model}
                    onChange={(e) => setApiInputs({...apiInputs, ollama_model: e.target.value})}
                  />
                </div>

                <button id="btn-save-settings" type="submit" className="btn-primary" style={{ marginTop: '8px' }}>
                  Save Credentials
                </button>
              </form>
            </div>

            <div className="panel-card settings-card">
              <div>
                <h3 className="panel-title" style={{ borderBottom: 'none', paddingBottom: '0' }}>Custom Theme Options</h3>
                <p className="card-desc" style={{ marginTop: '8px' }}>Select custom visual accent schemes for the workspace dashboard</p>
              </div>

              <div className="theme-picker-grid">
                <div className={`theme-card ${theme === 'rose' ? 'active' : ''}`} onClick={() => handleThemeChange('rose')}>
                  <div className="theme-circle rose" />
                  <span className="theme-name">Rose Gold</span>
                </div>
                <div className={`theme-card ${theme === 'blue' ? 'active' : ''}`} onClick={() => handleThemeChange('blue')}>
                  <div className="theme-circle blue" />
                  <span className="theme-name">Ocean Blue</span>
                </div>
                <div className={`theme-card ${theme === 'green' ? 'active' : ''}`} onClick={() => handleThemeChange('green')}>
                  <div className="theme-circle green" />
                  <span className="theme-name">Emerald</span>
                </div>
                <div className={`theme-card ${theme === 'orange' ? 'active' : ''}`} onClick={() => handleThemeChange('orange')}>
                  <div className="theme-circle orange" />
                  <span className="theme-name">Amber</span>
                </div>
              </div>

              <div style={{ marginTop: '10px', borderTop: '1px solid var(--border-color)', paddingTop: '16px' }}>
                <h3 className="panel-title" style={{ borderBottom: 'none', paddingBottom: '0', fontSize: '14px' }}>Platform Integrity Status</h3>
              </div>

              <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', padding: '10px 14px', background: 'rgba(255,255,255,0.02)', borderRadius: '6px', fontSize: '13px' }}>
                  <span style={{ fontWeight: 600 }}>FastAPI Server Connection</span>
                  <span style={{ color: 'var(--success)', fontWeight: 700 }}>Active (Port 8000)</span>
                </div>

                <div style={{ display: 'flex', justifyContent: 'space-between', padding: '10px 14px', background: 'rgba(255,255,255,0.02)', borderRadius: '6px', fontSize: '13px' }}>
                  <span style={{ fontWeight: 600 }}>Anyparser-core Bindings</span>
                  <span style={{ color: config.anyparser_api_key_configured ? 'var(--success)' : 'var(--warning)', fontWeight: 700 }}>
                    {config.anyparser_api_key_configured ? 'Configured' : 'Simulating'}
                  </span>
                </div>

                <div style={{ display: 'flex', justifyContent: 'space-between', padding: '10px 14px', background: 'rgba(255,255,255,0.02)', borderRadius: '6px', fontSize: '13px' }}>
                  <span style={{ fontWeight: 600 }}>CrewAI Agent Framework</span>
                  <span style={{ color: config.openai_api_key_configured || config.anthropic_api_key_configured || config.gemini_api_key_configured ? 'var(--success)' : 'var(--warning)', fontWeight: 700 }}>
                    {config.openai_api_key_configured || config.anthropic_api_key_configured || config.gemini_api_key_configured ? 'Live Ready' : 'Simulating Mode'}
                  </span>
                </div>

                <div style={{ display: 'flex', justifyContent: 'space-between', padding: '10px 14px', background: 'rgba(255,255,255,0.02)', borderRadius: '6px', fontSize: '13px' }}>
                  <span style={{ fontWeight: 600 }}>Local Env File (.env)</span>
                  <span style={{ color: config.env_file_exists ? 'var(--success)' : 'var(--text-muted)', fontWeight: 700 }}>
                    {config.env_file_exists ? 'Provisioned' : 'Not Found'}
                  </span>
                </div>

                <div style={{ display: 'flex', justifyContent: 'space-between', padding: '10px 14px', background: 'rgba(255,255,255,0.02)', borderRadius: '6px', fontSize: '13px' }}>
                  <span style={{ fontWeight: 600 }}>Ollama Local Engine</span>
                  <span style={{ color: 'var(--success)', fontWeight: 700 }}>
                    {config.ollama_model} ({config.ollama_host})
                  </span>
                </div>
              </div>
            </div>

          </div>
        )}

      </main>
    </div>
  );
}

export default App;
