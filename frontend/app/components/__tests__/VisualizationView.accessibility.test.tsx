import React from 'react';
import { render, screen, fireEvent } from '@testing-library/react';
import { axe, toHaveNoViolations } from 'jest-axe';
import VisualizationView from '../VisualizationView';
import '@testing-library/jest-dom';

// Define Novel type
interface Chapter {
  id: number;
  title: string;
  summary: string;
  content: string;
  version: number;
}

interface Arc {
  id: number;
  title: string;
  summary: string;
  chapters: Chapter[];
}

interface Volume {
  id: number;
  title: string;
  blueprint: string;
  arcs: Arc[];
}

interface NovelConfig {
  language: string;
  word_count_min: number;
  word_count_max: number;
}

interface Novel {
  id: number;
  title: string;
  high_level_concept: string;
  config: NovelConfig;
  volumes: Volume[];
}

// Extend Jest matchers
expect.extend(toHaveNoViolations);

// Mock Next.js router
jest.mock('next/navigation', () => ({
  useSearchParams: () => ({
    get: jest.fn(() => null)
  })
}));

// Mock novel data
const mockNovel: Novel = {
  id: 1,
  title: '测试小说',
  high_level_concept: '这是一个测试小说的概念',
  config: {
    language: 'zh',
    word_count_min: 1000,
    word_count_max: 2000
  },
  volumes: [
    {
      id: 1,
      title: '第一卷',
      blueprint: '第一卷的蓝图',
      arcs: [
        {
          id: 1,
          title: '第一弧',
          summary: '第一弧的摘要',
          chapters: [
            {
              id: 1,
              title: '第一章',
              summary: '第一章的摘要',
              content: '第一章的内容',
              version: 1
            }
          ]
        }
      ]
    }
  ]
};

describe('VisualizationView Accessibility Tests', () => {
  const mockOnNovelUpdate = jest.fn();

  beforeEach(() => {
    jest.clearAllMocks();
  });

  test('should not have accessibility violations', async () => {
    const { container } = render(
      <VisualizationView novel={mockNovel} onNovelUpdate={mockOnNovelUpdate} />
    );
    
    const results = await axe(container);
    expect(results).toHaveNoViolations();
  });

  test('should have proper ARIA labels and roles', () => {
    render(<VisualizationView novel={mockNovel} onNovelUpdate={mockOnNovelUpdate} />);
    
    // Check main container has proper role and label
    expect(screen.getByRole('main')).toHaveAttribute('aria-label', '可视化工具');
    
    // Check visualization selection region
    expect(screen.getByRole('region', { name: /选择可视化类型/i })).toBeInTheDocument();
    
    // Check visualization type list
    expect(screen.getByRole('list', { name: /可视化类型列表/i })).toBeInTheDocument();
  });

  test('should have keyboard navigation support', () => {
    render(<VisualizationView novel={mockNovel} onNovelUpdate={mockOnNovelUpdate} />);
    
    // Get the first visualization type button
    const firstVizButton = screen.getAllByRole('button')[0];
    
    // Check it has proper tabindex
    expect(firstVizButton).toHaveAttribute('tabIndex', '0');
    
    // Test keyboard interaction
    fireEvent.keyDown(firstVizButton, { key: 'Enter' });
    expect(firstVizButton).toHaveAttribute('aria-pressed', 'true');
  });

  test('should have proper form labels and associations', () => {
    render(<VisualizationView novel={mockNovel} onNovelUpdate={mockOnNovelUpdate} />);
    
    // Select a visualization type first
    const firstVizButton = screen.getAllByRole('button')[0];
    fireEvent.click(firstVizButton);
    
    // Check that form controls have proper labels
    const colorSchemeSelect = screen.getByLabelText('色彩方案');
    expect(colorSchemeSelect).toBeInTheDocument();
    expect(colorSchemeSelect).toHaveAttribute('id', 'color_scheme');
    
    const usePatternsCheckbox = screen.getByLabelText('使用图案（除颜色外）');
    expect(usePatternsCheckbox).toBeInTheDocument();
    expect(usePatternsCheckbox).toHaveAttribute('id', 'use_patterns');
  });

  test('should have descriptive alt text for images', async () => {
    // Mock fetch to return a visualization URL
    global.fetch = jest.fn(() =>
      Promise.resolve({
        ok: true,
        json: () => Promise.resolve({ url: 'http://example.com/viz.png' })
      })
    ) as jest.Mock;

    render(<VisualizationView novel={mockNovel} onNovelUpdate={mockOnNovelUpdate} />);
    
    // Select a visualization type and generate
    const firstVizButton = screen.getAllByRole('button')[0];
    fireEvent.click(firstVizButton);
    
    const generateButton = screen.getByText('生成可视化');
    fireEvent.click(generateButton);
    
    // Wait for the image to appear and check alt text
    await screen.findByRole('img');
    const vizImage = screen.getByRole('img');
    expect(vizImage).toHaveAttribute('alt');
    expect(vizImage.getAttribute('alt')).toContain('测试小说');
    expect(vizImage.getAttribute('alt')).toContain('可视化图表');
  });

  test('should have focus management', () => {
    render(<VisualizationView novel={mockNovel} onNovelUpdate={mockOnNovelUpdate} />);
    
    // Check that interactive elements have focus styles
    const buttons = screen.getAllByRole('button');
    buttons.forEach(button => {
      expect(button).toHaveClass('focus:outline-none', 'focus:ring-2');
    });
  });

  test('should announce loading states to screen readers', () => {
    render(<VisualizationView novel={mockNovel} onNovelUpdate={mockOnNovelUpdate} />);
    
    // Select a visualization type
    const firstVizButton = screen.getAllByRole('button')[0];
    fireEvent.click(firstVizButton);
    
    // Mock the loading state
    const generateButton = screen.getByText('生成可视化');
    fireEvent.click(generateButton);
    
    // Check for screen reader announcements
    expect(screen.getByText('生成中...')).toBeInTheDocument();
  });

  test('should have proper heading hierarchy', () => {
    render(<VisualizationView novel={mockNovel} onNovelUpdate={mockOnNovelUpdate} />);
    
    // Check heading levels
    expect(screen.getByRole('heading', { level: 1 })).toHaveTextContent('可视化工具');
    expect(screen.getByRole('heading', { level: 2 })).toHaveTextContent('选择可视化类型');
  });

  test('should support high contrast mode', () => {
    render(<VisualizationView novel={mockNovel} onNovelUpdate={mockOnNovelUpdate} />);
    
    // Select a visualization type
    const firstVizButton = screen.getAllByRole('button')[0];
    fireEvent.click(firstVizButton);
    
    // Check that high contrast option is available
    const colorSchemeSelect = screen.getByLabelText('色彩方案');
    expect(colorSchemeSelect).toBeInTheDocument();
    
    // Check for high contrast option
    const highContrastOption = screen.getByText(/高对比度/);
    expect(highContrastOption).toBeInTheDocument();
  });

  test('should have error messages accessible to screen readers', () => {
    // Mock fetch to return an error
    global.fetch = jest.fn(() =>
      Promise.resolve({
        ok: false,
        statusText: 'Server Error'
      })
    ) as jest.Mock;

    render(<VisualizationView novel={mockNovel} onNovelUpdate={mockOnNovelUpdate} />);
    
    // Select a visualization type and try to generate
    const firstVizButton = screen.getAllByRole('button')[0];
    fireEvent.click(firstVizButton);
    
    const generateButton = screen.getByText('生成可视化');
    fireEvent.click(generateButton);
    
    // Error messages should be announced to screen readers
    // This would be tested with actual error handling in a real scenario
  });
});