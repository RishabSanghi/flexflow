// frontend/src/components/chat/ChatInput.jsx

import React, { useState, useRef, useEffect } from 'react';
import { ArrowUp, X, FileSpreadsheet, Info } from 'lucide-react';
import FileUpload from '../FileUpload';
import { MODEL_CONFIG } from '../../config/modelConfig';

const estimateTokenCount = (text) => {
  if (!text) return 0;
  const asciiCharCount = [...text].filter(char => char.charCodeAt(0) <= 127).length;
  return Math.max(1, Math.ceil(asciiCharCount / 4));
};

const TokenInfoTooltip = ({ isDarkMode, showTooltip }) => {
  if (!showTooltip) return null;
  
  return (
    <div className={`absolute left-full top-1/2 transform -translate-y-1/2 ml-2 px-3 py-1.5 text-xs rounded-lg shadow-lg w-64 ${
      isDarkMode ? 'bg-gray-800 text-gray-200' : 'bg-white text-gray-800'}`}>
      <div className="mb-1">
        <span className="font-semibold">Tokens :</span> Approx 4 characters = 1 token
      </div>
      <div>
        <span className="font-semibold">Credits :</span> Total Run Cost
      </div>
    </div>
  );
};

const getCreditCost = (tokens, selectedModel) => {
  const MODEL_COSTS = {
    "deepseek-v3.2-exp": {
      base_tokens: 500,
      token_cost: 1,
      increment_cost: 1
    },
    "deepseek-r1": {
      base_tokens: 500,
      token_cost: 2,
      increment_cost: 2
    },
    "llama-3-8b-instruct": {
      base_tokens: 500,
      token_cost: 1,
      increment_cost: 1
    },
    "gpt-5-mini": {
      base_tokens: 500,
      token_cost: 3,
      increment_cost: 3
    },
    "gpt-5": {
      base_tokens: 500,
      token_cost: 4,
      increment_cost: 4
    },
    "claude-3.5-haiku": {
      base_tokens: 500,
      token_cost: 2,
      increment_cost: 2
    },
    "claude-4.5-sonnet": {
      base_tokens: 500,
      token_cost: 4,
      increment_cost: 4
    },
    "gemini-2.5-flash": {
      base_tokens: 500,
      token_cost: 1,
      increment_cost: 1
    },
    "gemini-2.5-pro": {
      base_tokens: 500,
      token_cost: 4,
      increment_cost: 4
    }
  };

  const modelConfig = MODEL_COSTS[selectedModel];
  if (!modelConfig) return 1;

  const baseCost = modelConfig.token_cost;
  const remainingTokens = Math.max(0, tokens - modelConfig.base_tokens);
  const incrementCost = Math.ceil(remainingTokens / 500) * modelConfig.increment_cost;

  return baseCost + incrementCost;
};

const ChatInput = ({
  message,
  setMessage,
  handleSubmit,
  isDarkMode,
  activeTab,
  error,
  selectedModel,
  selectedChatId,
  setShowOnboarding
}) => {
  const textareaRef = useRef(null);
  const [uploadedFile, setUploadedFile] = useState(null);
  const [uploadedFileName, setUploadedFileName] = useState(null);
  const [tokenCount, setTokenCount] = useState(0);
  const [showError, setShowError] = useState(false);
  const [showTokenTooltip, setShowTokenTooltip] = useState(false);

  useEffect(() => {
    setUploadedFile(null);
    setUploadedFileName(null);
  }, [selectedChatId, activeTab]);

  useEffect(() => {
    let totalTokens = estimateTokenCount(message);
    
    if (uploadedFile) {
      if (uploadedFile.type === 'png' || uploadedFile.type === 'jpg') {
        totalTokens += estimateTokenCount(uploadedFile.content);
      } else if (typeof uploadedFile.content === 'object') {
        totalTokens += estimateTokenCount(JSON.stringify(uploadedFile.content));
      } else if (typeof uploadedFile.content === 'string') {
        totalTokens += estimateTokenCount(uploadedFile.content);
      } else if (typeof uploadedFile.content === 'pdf') {
        totalTokens += estimateTokenCount(uploadedFile.content);
      }
    }
    
    setTokenCount(totalTokens);
  }, [message, uploadedFile]);

  useEffect(() => {
    let timeoutId;
    
    if (error?.includes('Insufficient credits') || error?.includes('Content flagged')) {
      setShowError(true);
      timeoutId = setTimeout(() => {
        setShowError(false);
      }, 5000);
    }

    return () => {
      if (timeoutId) clearTimeout(timeoutId);
    };
  }, [error]);

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleFormSubmit(e);
    }
  };

  const adjustTextareaHeight = () => {
    const textarea = textareaRef.current;
    if (textarea) {
      textarea.style.height = 'auto';
      textarea.style.height = `${Math.min(textarea.scrollHeight, 200)}px`;
    }
  };

  const handleFormSubmit = (e) => {
    e.preventDefault();
    if (!message.trim() && !uploadedFile) return;

    handleSubmit(e, uploadedFile, tokenCount);
    setMessage('');
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto';
    }
  };

  const handleFileUpload = (fileData) => {
    setUploadedFileName(fileData ? fileData.originalName || fileData.type : null);
    setUploadedFile(fileData);
  };

  return (
    <div className={`border-t ${isDarkMode ? 'bg-gray-800 border-gray-700' : 'bg-white border-gray-200'}`}>
      <div className="flex flex-col max-w-4xl mx-auto px-3">
        {uploadedFileName && (
          <div className={`mt-2 p-2 rounded-lg flex items-center gap-2 w-fit ${
            isDarkMode ? 'bg-gray-700' : 'bg-gray-100'
          }`}>
            <FileSpreadsheet size={20} className="text-gray-500" />
            <span className={`text-sm ${isDarkMode ? 'text-gray-300' : 'text-gray-700'}`}>
              {uploadedFileName}
            </span>
            <button
              onClick={() => handleFileUpload(null)}
              className={`p-1 rounded-full ${isDarkMode ? 'hover:bg-gray-600' : 'hover:bg-gray-200'}`}
            >
              <X size={16} className="text-gray-500" />
            </button>
          </div>
        )}

<form onSubmit={handleFormSubmit} className="relative flex flex-col w-full py-2">
  <div className="flex items-center gap-2 w-full">
    {MODEL_CONFIG[selectedModel]?.supportsFiles && (
      <FileUpload
        isDarkMode={isDarkMode}
        onFileUpload={handleFileUpload}
        selectedModel={selectedModel}
      />
    )}

    <div className="relative flex-1">
      {error?.includes('Insufficient credits') && showError && (
        <div className="text-red-500 text-sm whitespace-nowrap">
          Insufficient credits. Please purchase more credits to continue.
        </div>
      )}
      {error?.includes('Content flagged') && showError && (
        <div className="text-red-500 text-sm whitespace-wrap">
          This content has been flagged for : {error.split('for:')[1] || 'inappropriate content'}. Please revise and try again.
        </div>
      )}
      <textarea
        ref={textareaRef}
        value={message}
        onChange={(e) => {
          setMessage(e.target.value);
          adjustTextareaHeight();
        }}
        onKeyDown={handleKeyDown}
        placeholder={activeTab === 'chat' ? 'Type your message here...' : 'Describe an image...'}
        className={`w-full min-h-[42px] max-h-[200px] p-2 pr-16 rounded-lg border resize-none overflow-auto ${
          isDarkMode
            ? 'bg-gray-700 border-gray-600 text-white placeholder-gray-400'
            : 'bg-white border-gray-300 placeholder-gray-500'
        } focus:ring-theme-500 focus:border-theme-500 outline-none`}
        rows={1}
      />
      {message.trim() && (
        <button
          type="submit"
          className="absolute top-1/2 right-2 transform -translate-y-2/3 flex items-center justify-center h-8 w-8 bg-theme-500 text-white rounded-full hover:bg-theme-600 focus:outline-none focus:ring-2 focus:ring-theme-500 ring-offset-2"
        >
          <ArrowUp size={14} strokeWidth={4} />
        </button>
      )}
    </div>

    <div
      onMouseEnter={() => setShowTokenTooltip(true)}
      onMouseLeave={() => setShowTokenTooltip(false)}
      className={`px-2 py-0.5 text-xs inline-flex items-center justify-center rounded bg-gray-200 bg-opacity-75 dark:bg-gray-700 ${
        isDarkMode ? 'text-gray-300' : 'text-gray-600'
      }`}>
      <TokenInfoTooltip isDarkMode={isDarkMode} showTooltip={showTokenTooltip} />
      {tokenCount} {tokenCount === 1 ? 'token' : 'tokens'} • {getCreditCost(tokenCount, selectedModel)} {getCreditCost(tokenCount, selectedModel) === 1 ? 'credit' : 'credits'}
    </div>

    <button
      type="button"
      onClick={() => setShowOnboarding(true)}
      className={`p-2 rounded-lg transition-colors ${
        isDarkMode ? 'hover:bg-gray-700 text-gray-400' : 'hover:bg-gray-100 text-gray-500'
      } ml-auto`}
      title="Help"
    >
      <Info size={16} />
    </button>
  </div>
</form>

      </div>
    </div>
  );
};

export default ChatInput;