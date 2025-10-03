import React from 'react';
import { motion } from 'framer-motion';
import { Brain } from 'lucide-react';
import { isMobileDevice } from '../utils/deviceDetection';

const BenchmarkSection = () => {
  const isMobile = isMobileDevice();

  const benchmarkData = {
    categories: [
      {
        name: "General Knowledge & Reasoning",
        metrics: [
          ["MMLU (EM)", "89.2", "87.6", "89.7", "88.4"],
          ["MMLU-Redux (EM)", "90.8", "86.3", "88.6", "87.1"],
          ["MMLU-Pro (EM)", "76.4", "72.1", "75.5", "73.8"],
          ["GPQA Diamond (CoT)", "61.3", "58.7", "59.4", "60.2"]
        ]
      },
      {
        name: "Code Generation",
        metrics: [
          ["HumanEval-Mul (Pass@1)", "85.7", "82.3", "84.8", "83.2"],
          ["SWE-bench Verified (% Resolved)", "79.5", "68.4", "77.2", "72.1"],
          ["LiveCodeBench (Pass@1)", "45.2", "38.6", "40.6", "42.3"]
        ]
      },
      {
        name: "Mathematical Reasoning",
        metrics: [
          ["MATH-500 (EM)", "94.8", "89.2", "92.0", "91.6"],
          ["AIME 2024 (Pass@1)", "48.6", "34.2", "42.8", "41.3"],
          ["BigBench Hard (Avg)", "87.3", "82.4", "85.7", "84.9"]
        ]
      }
    ],
    models: ["Claude-4.5-Sonnet", "GPT-5", "DeepSeek-V3.2", "Gemini-2.5-Pro"]
  };

  return (
    <div className="min-h-screen bg-gradient-to-b from-gray-800 via-gray-900 to-gray-800 py-12 md:py-20">
      <div className="max-w-7xl mx-auto px-4 md:px-8">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.8 }}
          className="text-center mb-8 md:mb-16"
        >
          <div className="flex items-center justify-center gap-3 mb-6">
            <div className="p-3 rounded-lg bg-theme-500/20 border border-theme-500/30">
              <Brain className="text-theme-500" size={24} />
            </div>
          </div>
          <h2 className="text-2xl md:text-4xl font-light mb-4 bg-gradient-to-r from-white via-theme-400 to-theme-600 bg-clip-text text-transparent">
            Our Current Favourite Model
          </h2>
          <p className="text-base md:text-xl text-gray-400 max-w-2xl mx-auto">
            Claude 4.5 Sonnet leads the pack with exceptional performance in most areas
          </p>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.8, delay: 0.2 }}
          className="relative overflow-x-auto rounded-xl border border-gray-700/50"
        >
          <div className="overflow-hidden">
            {isMobile ? (
              // Mobile Layout
              <div className="grid gap-4 p-4">
                {benchmarkData.categories.map((category, categoryIndex) => (
                  <div key={categoryIndex} className="bg-gray-800/60 rounded-lg overflow-hidden">
                    <div className="px-4 py-2 text-theme-400 font-semibold border-b border-gray-700/50">
                      {category.name}
                    </div>
                    {category.metrics.map((row, rowIndex) => (
                      <div key={rowIndex} className="p-4 border-b border-gray-700/50 last:border-0">
                        <div className="text-white font-medium mb-2">{row[0]}</div>
                        <div className="grid grid-cols-2 gap-2 text-sm">
                          {benchmarkData.models.map((model, modelIndex) => {
                            const score = row[modelIndex + 1];
                            const isHighest = Math.max(...row.slice(1).map(x => parseFloat(x))) === parseFloat(score);
                            return (
                              <div 
                                key={modelIndex}
                                className={`flex justify-between p-2 rounded ${
                                  isHighest ? 'bg-theme-500/20 text-theme-400' : 'bg-gray-900/50 text-gray-400'
                                }`}
                              >
                                <span className="text-xs">{model}</span>
                                <span>{score}</span>
                              </div>
                            );
                          })}
                        </div>
                      </div>
                    ))}
                  </div>
                ))}
              </div>
            ) : (
              // Desktop Layout
              <table className="w-full text-sm">
                <thead>
                  <tr className="bg-gray-800/80">
                    <th className="px-6 py-4 text-left text-gray-300 font-medium">Benchmark (Metric)</th>
                    {benchmarkData.models.map((model, i) => (
                      <th key={i} className="px-6 py-4 text-left text-theme-400 font-medium">
                        {model}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {benchmarkData.categories.map((category, categoryIndex) => (
                    <React.Fragment key={categoryIndex}>
                      <tr className="bg-gray-800/60">
                        <td colSpan={benchmarkData.models.length + 1} className="px-6 py-3 text-theme-400 font-semibold">
                          {category.name}
                        </td>
                      </tr>
                      {category.metrics.map((row, rowIndex) => (
                        <tr key={`${categoryIndex}-${rowIndex}`} className="border-t border-gray-700/50 bg-gray-900/50 hover:bg-gray-800/50 transition-colors">
                          {row.map((cell, cellIndex) => {
                            const isMetricValue = cellIndex > 0;
                            const isHighestInRow = isMetricValue && 
                              Math.max(...row.slice(1).map(x => parseFloat(x))) === parseFloat(cell);
                            
                            return (
                              <td 
                                key={cellIndex}
                                className={`px-6 py-4 ${
                                  cellIndex === 0 
                                    ? 'text-gray-300' 
                                    : isHighestInRow
                                      ? 'text-theme-400 font-medium'
                                      : 'text-gray-400'
                                }`}
                              >
                                {cell}
                              </td>
                            );
                          })}
                        </tr>
                      ))}
                    </React.Fragment>
                  ))}
                </tbody>
              </table>
            )}
          </div>
        </motion.div>
      </div>
    </div>
  );
};

export default BenchmarkSection;