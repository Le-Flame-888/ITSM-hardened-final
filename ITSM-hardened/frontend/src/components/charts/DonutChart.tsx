import React from 'react';

interface DonutChartProps {
  data: {
    label: string;
    value: number;
    color: string;
  }[];
  totalValue: number;
  size?: number;
  strokeWidth?: number;
}

export const DonutChart: React.FC<DonutChartProps> = ({ 
  data, 
  totalValue,
  size = 100,
  strokeWidth = 20
}) => {
  const radius = 50 - strokeWidth / 2;
  const circumference = 2 * Math.PI * radius;

  // Pre-calculate offsets to avoid mutating during render
  let offsetAcc = 0;
  const calculatedData = data.map(item => {
    const strokeDasharray = `${(item.value / totalValue) * circumference} ${circumference}`;
    const strokeDashoffset = -offsetAcc;
    offsetAcc += (item.value / totalValue) * circumference;
    return { ...item, strokeDasharray, strokeDashoffset };
  });

  return (
    <svg viewBox="0 0 100 100" className="w-full h-full" style={{ width: size, height: size }}>
      <circle 
        cx="50" 
        cy="50" 
        r={radius} 
        fill="none" 
        stroke="currentColor" 
        className="text-gray-100 dark:text-gray-800"
        strokeWidth={strokeWidth} 
      />
      {calculatedData.map((item, index) => {
        if (item.value === 0) return null;
        return (
          <circle 
            key={index}
            cx="50" 
            cy="50" 
            r={radius} 
            fill="none" 
            stroke={item.color} 
            strokeWidth={strokeWidth} 
            strokeDasharray={item.strokeDasharray} 
            strokeDashoffset={item.strokeDashoffset} 
            transform="rotate(-90 50 50)" 
            className="transition-all duration-1000 ease-out"
          />
        );
      })}
    </svg>
  );
};
