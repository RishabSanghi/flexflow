import React from 'react';
import { Copy, Check } from 'lucide-react';

const CodeBlock = ({ code, isDarkMode }) => {
  const [copied, setCopied] = React.useState(false);

  const handleCopy = async () => {
    await navigator.clipboard.writeText(code);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className={`relative mt-2 rounded-lg overflow-hidden ${
      isDarkMode ? 'bg-gray-800' : 'bg-gray-100'
    }`}>
      <button
        onClick={handleCopy}
        className={`absolute right-2 top-2 p-2 rounded-lg transition-colors ${
          isDarkMode 
            ? 'hover:bg-gray-700 text-gray-400 hover:text-white'
            : 'hover:bg-gray-200 text-gray-600 hover:text-gray-900'
        }`}
      >
        {copied ? <Check size={16} /> : <Copy size={16} />}
      </button>
      <pre className="p-4 overflow-x-auto">
        <code className={isDarkMode ? 'text-white' : 'text-gray-900'}>
          {code}
        </code>
      </pre>
    </div>
  );
};

export default CodeBlock;