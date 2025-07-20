'use client';

import React from 'react';
import BookAnalysisWorkbench from '../components/BookAnalysisWorkbench';
import TopNavigation from '../components/TopNavigation';

export default function TestBookAnalysis() {
  return (
    <div className="min-h-screen bg-gray-50">
      <TopNavigation currentView="book_analysis" />
      <BookAnalysisWorkbench />
    </div>
  );
} 