import React, { useState, useEffect, useRef, useCallback } from 'react';
import { useSearchParams } from 'next/navigation';
import VisualizationExportDialog from './VisualizationExportDialog';
import VisualizationShareDialog from './VisualizationShareDialog';

interface VisualizationViewProps {
  novel: Novel;
  onNovelUpdate: () => void;
}

interface VisualizationOption {
  id: string;
  name: string;
  description: string;
  type: string;
}

// Define color scheme types
type ColorSchemeKey = 'default' | 'deuteranopia' | 'protanopia' | 'tritanopia' | 'monochromacy' | 'highContrast';

interface ColorScheme {
  name: string;
  description: string;
  colors: {
    primary: string;
    secondary: string;
    accent: string;
    warning: string;
    error: string;
    info: string;
    success: string;
  };
}

interface VisualizationOptions {
  color_scheme: ColorSchemeKey;
  use_patterns: boolean;
  use_labels: boolean;
  use_symbols: boolean;
  [key: string]: any; // For other specific options
}

// Define Novel type
export interface Chapter {
  id: number;
  title: string;
  summary: string;
  content: string;
  version: number;
}

export interface Arc {
  id: number;
  title: string;
  summary: string;
  chapters: Chapter[];
}

export interface Volume {
  id: number;
  title: string;
  blueprint: string;
  arcs: Arc[];
}

export interface NovelConfig {
  language: string;
  word_count_min: number;
  word_count_max: number;
}

export interface Novel {
  id: number;
  title: string;
  high_level_concept: string;
  config: NovelConfig;
  volumes: Volume[];
}


/**
 * VisualizationView Component - Accessibility Testing Notes
 * 
 * This component implements comprehensive accessibility features:
 * 1. ARIA roles and labels for screen readers
 * 2. Keyboard navigation support
 * 3. Color blindness support with multiple color schemes
 * 4. Focus management and visual indicators
 * 5. Descriptive alt text for visualizations
 * 
 * Testing Requirements:
 * - Run axe-core automated accessibility tests
 * - Test with screen readers (NVDA, JAWS, VoiceOver)
 * - Verify keyboard navigation works completely
 * - Test color blindness simulations
 * - Validate WCAG 2.1 AA compliance
 */
export default function VisualizationView({ novel, onNovelUpdate }: VisualizationViewProps) {
  const searchParams = useSearchParams();
  const [selectedVisualization, setSelectedVisualization] = useState<string | null>(null);
  const [visualizationOptions, setVisualizationOptions] = useState<VisualizationOptions>({
    color_scheme: 'default',
    use_patterns: false,
    use_labels: true,
    use_symbols: false
  });
  const [isGenerating, setIsGenerating] = useState(false);
  const [visualizationUrl, setVisualizationUrl] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  // Export and share dialog states
  const [isExportDialogOpen, setIsExportDialogOpen] = useState(false);
  const [isShareDialogOpen, setIsShareDialogOpen] = useState(false);
  const [isExporting, setIsExporting] = useState(false);
  const [isSharing, setIsSharing] = useState(false);
  const [shareUrl, setShareUrl] = useState<string | null>(null);

  // Refs for focus management
  const mainContentRef = useRef<HTMLDivElement>(null);
  const skipLinkRef = useRef<HTMLAnchorElement>(null);
  const generateButtonRef = useRef<HTMLButtonElement>(null);



  // Use onNovelUpdate directly when needed

  // Handle visualization selection from URL parameters
  useEffect(() => {
    const vizType = searchParams.get('visualization');
    const chapterId = searchParams.get('chapterId');

    if (vizType) {
      setSelectedVisualization(vizType);

      // Reset options to defaults based on visualization type
      const defaultOptions = getDefaultOptions(vizType);

      // If a chapter ID is specified, add it to the options
      if (chapterId) {
        setVisualizationOptions({
          ...defaultOptions,
          chapterId: parseInt(chapterId)
        } as VisualizationOptions);
      } else {
        setVisualizationOptions(defaultOptions);
      }

      // Auto-generate the visualization
      setTimeout(() => {
        handleGenerateVisualization();
      }, 500);
    }
  }, [searchParams]);

  // Available visualization types
  const visualizationTypes: VisualizationOption[] = [
    {
      id: 'novel_structure',
      name: '小说结构',
      description: '可视化小说的章节和卷结构',
      type: 'image'
    },
    {
      id: 'character_relationships',
      name: '角色关系',
      description: '可视化角色之间的关系网络',
      type: 'image'
    },
    {
      id: 'timeline',
      name: '时间线',
      description: '可视化故事的时间线和事件',
      type: 'image'
    },
    {
      id: 'world_map',
      name: '世界地图',
      description: '可视化故事的地理位置和设定',
      type: 'image'
    },
    {
      id: 'character_arcs',
      name: '角色弧线',
      description: '可视化角色在故事中的发展轨迹',
      type: 'image'
    },
    {
      id: 'theme_analysis',
      name: '主题分析',
      description: '可视化故事中的主题和元素',
      type: 'image'
    },
    {
      id: 'dashboard',
      name: '综合仪表盘',
      description: '包含所有可视化的综合视图',
      type: 'html'
    }
  ];

  // Handle visualization selection
  const handleVisualizationSelect = (vizId: string) => {
    setSelectedVisualization(vizId);
    setVisualizationUrl(null);
    setError(null);

    // Reset options to defaults based on visualization type
    const defaultOptions = getDefaultOptions(vizId);
    setVisualizationOptions(defaultOptions);

    // Announce selection to screen readers
    const vizName = visualizationTypes.find(v => v.id === vizId)?.name;
    const announceMessage = `已选择${vizName}可视化类型`;

    // Use aria-live region to announce the change
    const liveRegion = document.getElementById('viz-live-region');
    if (liveRegion) {
      liveRegion.textContent = announceMessage;
    }
  };

  // Color schemes for accessibility
  const colorSchemes: Record<ColorSchemeKey, ColorScheme> = {
    default: {
      name: '默认',
      description: '标准色彩方案',
      colors: {
        primary: '#3B82F6', // blue-500
        secondary: '#10B981', // green-500
        accent: '#8B5CF6', // purple-500
        warning: '#F59E0B', // amber-500
        error: '#EF4444', // red-500
        info: '#3B82F6', // blue-500
        success: '#10B981', // green-500
      }
    },
    deuteranopia: {
      name: '绿色盲',
      description: '适用于绿色盲（红绿色盲中最常见）',
      colors: {
        primary: '#0072B2', // blue
        secondary: '#E69F00', // orange
        accent: '#56B4E9', // light blue
        warning: '#D55E00', // red-orange
        error: '#CC79A7', // pink
        info: '#0072B2', // blue
        success: '#E69F00', // orange
      }
    },
    protanopia: {
      name: '红色盲',
      description: '适用于红色盲',
      colors: {
        primary: '#0072B2', // blue
        secondary: '#F0E442', // yellow
        accent: '#56B4E9', // light blue
        warning: '#E69F00', // orange
        error: '#D55E00', // red-orange
        info: '#0072B2', // blue
        success: '#F0E442', // yellow
      }
    },
    tritanopia: {
      name: '蓝色盲',
      description: '适用于蓝色盲（较少见）',
      colors: {
        primary: '#E69F00', // orange
        secondary: '#F0E442', // yellow
        accent: '#D55E00', // red-orange
        warning: '#0072B2', // blue
        error: '#CC79A7', // pink
        info: '#E69F00', // orange
        success: '#F0E442', // yellow
      }
    },
    monochromacy: {
      name: '全色盲',
      description: '适用于全色盲（黑白视觉）',
      colors: {
        primary: '#000000', // black
        secondary: '#666666', // dark gray
        accent: '#333333', // darker gray
        warning: '#999999', // light gray
        error: '#000000', // black
        info: '#666666', // dark gray
        success: '#333333', // darker gray
      }
    },
    highContrast: {
      name: '高对比度',
      description: '高对比度模式，适用于低视力用户',
      colors: {
        primary: '#FFFFFF', // white
        secondary: '#FFFF00', // yellow
        accent: '#00FFFF', // cyan
        warning: '#FFFF00', // yellow
        error: '#FF0000', // red
        info: '#FFFFFF', // white
        success: '#00FF00', // green
      }
    }
  };

  // Get default options for a visualization type
  const getDefaultOptions = (vizId: string): VisualizationOptions => {
    const baseOptions: VisualizationOptions = {
      color_scheme: 'default' as ColorSchemeKey, // Default color scheme
      use_patterns: false, // Use patterns in addition to colors
      use_labels: true, // Use text labels
      use_symbols: false, // Use symbols in addition to colors
    };

    switch (vizId) {
      case 'novel_structure':
        return {
          ...baseOptions,
          show_word_count: true,
          show_status: true,
          expand_chapters: false
        };
      case 'character_relationships':
        return {
          ...baseOptions,
          show_labels: true,
          layout_algorithm: 'spring'
        };
      case 'timeline':
        return {
          ...baseOptions,
          show_chapter_boundaries: true,
          highlight_flashbacks: true
        };
      case 'world_map':
        return {
          ...baseOptions,
          show_locations: true,
          show_paths: true,
          show_regions: true
        };
      case 'character_arcs':
        return {
          ...baseOptions,
          show_chapter_markers: true,
          normalize_values: true
        };
      case 'theme_analysis':
        return {
          ...baseOptions,
          visualization_type: 'radar',
          show_intensity: true
        };
      case 'dashboard':
        return {
          ...baseOptions,
          layout: 'grid',
          visualizations: [
            'novel_structure',
            'character_relationships',
            'timeline',
            'world_map',
            'character_arcs',
            'theme_analysis'
          ]
        };
      default:
        return baseOptions;
    }
  };

  // Handle option change
  const handleOptionChange = (optionName: string, value: any) => {
    if (optionName === 'color_scheme') {
      // Ensure color_scheme is treated as ColorSchemeKey
      setVisualizationOptions({
        ...visualizationOptions,
        color_scheme: value as ColorSchemeKey
      });
    } else {
      setVisualizationOptions({
        ...visualizationOptions,
        [optionName]: value
      });
    }
  };

  // Generate visualization
  const handleGenerateVisualization = async () => {
    if (!selectedVisualization) return;

    setIsGenerating(true);
    setError(null);

    try {
      const response = await fetch(`/api/v1/visualizations/${novel.id}/${selectedVisualization}`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(visualizationOptions)
      });

      if (!response.ok) {
        throw new Error(`Failed to generate visualization: ${response.statusText}`);
      }

      const data = await response.json();
      setVisualizationUrl(data.url);
    } catch (err) {
      console.error('Error generating visualization:', err);
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setIsGenerating(false);
    }
  };

  // Handle export dialog
  const handleExportDialog = () => {
    setIsExportDialogOpen(true);
  };

  // Handle export with options
  const handleExportWithOptions = async (format: string, exportOptions: Record<string, any>) => {
    if (!selectedVisualization || !visualizationUrl) return;

    setIsExporting(true);

    try {
      // Merge visualization options with export options
      const mergedOptions = {
        ...visualizationOptions,
        export: exportOptions
      };

      const response = await fetch(`/api/v1/visualizations/${novel.id}/${selectedVisualization}/export`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          format,
          options: mergedOptions
        })
      });

      if (!response.ok) {
        throw new Error(`Failed to export visualization: ${response.statusText}`);
      }

      const data = await response.json();

      // Create a download link
      const link = document.createElement('a');
      link.href = data.url;
      link.download = `${novel?.title || 'novel'}_${selectedVisualization}.${format}`;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);

      // Close the dialog
      setIsExportDialogOpen(false);
    } catch (err) {
      console.error('Error exporting visualization:', err);
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setIsExporting(false);
    }
  };

  // Handle quick export (without dialog)
  const handleQuickExport = async (format: string) => {
    if (!selectedVisualization || !visualizationUrl) return;

    try {
      const response = await fetch(`/api/v1/visualizations/${novel.id}/${selectedVisualization}/export`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          format,
          options: visualizationOptions
        })
      });

      if (!response.ok) {
        throw new Error(`Failed to export visualization: ${response.statusText}`);
      }

      const data = await response.json();

      // Create a download link
      const link = document.createElement('a');
      link.href = data.url;
      link.download = `${novel?.title || 'novel'}_${selectedVisualization}.${format}`;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
    } catch (err) {
      console.error('Error exporting visualization:', err);
      setError(err instanceof Error ? err.message : String(err));
    }
  };

  // Handle share dialog
  const handleShareDialog = () => {
    setIsShareDialogOpen(true);
    setShareUrl(null); // Reset share URL when opening dialog
  };

  // Handle share with options
  const handleShareWithOptions = async (shareOptions: Record<string, any>) => {
    if (!selectedVisualization || !visualizationUrl) return;

    setIsSharing(true);

    try {
      // Merge visualization options with share options
      const mergedOptions = {
        ...visualizationOptions,
        share: shareOptions
      };

      const response = await fetch(`/api/v1/visualizations/${novel.id}/${selectedVisualization}/share`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          options: mergedOptions
        })
      });

      if (!response.ok) {
        throw new Error(`Failed to share visualization: ${response.statusText}`);
      }

      const data = await response.json();
      setShareUrl(data.shareUrl);
    } catch (err) {
      console.error('Error sharing visualization:', err);
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setIsSharing(false);
    }
  };

  // Handle share (quick share without dialog)
  const handleShare = async () => {
    if (!selectedVisualization || !visualizationUrl) return;

    try {
      const response = await fetch(`/api/v1/visualizations/${novel.id}/${selectedVisualization}/share`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          options: visualizationOptions
        })
      });

      if (!response.ok) {
        throw new Error(`Failed to share visualization: ${response.statusText}`);
      }

      const data = await response.json();

      // Copy share link to clipboard
      navigator.clipboard.writeText(data.shareUrl);
      alert('分享链接已复制到剪贴板');
    } catch (err) {
      console.error('Error sharing visualization:', err);
      setError(err instanceof Error ? err.message : String(err));
    }
  };

  // Render accessibility options
  const renderAccessibilityOptions = () => {
    return (
      <div className="border-t border-gray-200 pt-4 mt-4">
        <h3 className="font-medium text-lg mb-3">无障碍选项</h3>
        <div className="space-y-4">
          <div className="flex flex-col">
            <label htmlFor="color_scheme" className="mb-1">色彩方案</label>
            <select
              id="color_scheme"
              value={visualizationOptions.color_scheme}
              onChange={(e) => handleOptionChange('color_scheme', e.target.value)}
              className="border rounded p-2"
            >
              {Object.entries(colorSchemes).map(([key, scheme]: [string, any]) => (
                <option key={key} value={key}>{scheme.name} - {scheme.description}</option>
              ))}
            </select>
          </div>

          <div className="flex items-center">
            <input
              type="checkbox"
              id="use_patterns"
              checked={visualizationOptions.use_patterns}
              onChange={(e) => handleOptionChange('use_patterns', e.target.checked)}
              className="mr-2"
            />
            <label htmlFor="use_patterns">使用图案（除颜色外）</label>
          </div>

          <div className="flex items-center">
            <input
              type="checkbox"
              id="use_labels"
              checked={visualizationOptions.use_labels}
              onChange={(e) => handleOptionChange('use_labels', e.target.checked)}
              className="mr-2"
            />
            <label htmlFor="use_labels">使用文本标签</label>
          </div>

          <div className="flex items-center">
            <input
              type="checkbox"
              id="use_symbols"
              checked={visualizationOptions.use_symbols}
              onChange={(e) => handleOptionChange('use_symbols', e.target.checked)}
              className="mr-2"
            />
            <label htmlFor="use_symbols">使用符号（除颜色外）</label>
          </div>
        </div>
      </div>
    );
  };

  // Render options for the selected visualization
  const renderOptions = () => {
    if (!selectedVisualization) return null;

    let specificOptions;
    switch (selectedVisualization) {
      case 'novel_structure':
        return (
          <div className="space-y-4">
            <div className="flex items-center">
              <input
                type="checkbox"
                id="show_word_count"
                checked={visualizationOptions.show_word_count}
                onChange={(e) => handleOptionChange('show_word_count', e.target.checked)}
                className="mr-2"
              />
              <label htmlFor="show_word_count">显示字数</label>
            </div>
            <div className="flex items-center">
              <input
                type="checkbox"
                id="show_status"
                checked={visualizationOptions.show_status}
                onChange={(e) => handleOptionChange('show_status', e.target.checked)}
                className="mr-2"
              />
              <label htmlFor="show_status">显示状态</label>
            </div>
            <div className="flex items-center">
              <input
                type="checkbox"
                id="expand_chapters"
                checked={visualizationOptions.expand_chapters}
                onChange={(e) => handleOptionChange('expand_chapters', e.target.checked)}
                className="mr-2"
              />
              <label htmlFor="expand_chapters">展开章节</label>
            </div>
          </div>
        );
      case 'character_relationships':
        return (
          <div className="space-y-4">
            <div className="flex items-center">
              <input
                type="checkbox"
                id="show_labels"
                checked={visualizationOptions.show_labels}
                onChange={(e) => handleOptionChange('show_labels', e.target.checked)}
                className="mr-2"
              />
              <label htmlFor="show_labels">显示标签</label>
            </div>
            <div className="flex flex-col">
              <label htmlFor="layout_algorithm" className="mb-1">布局算法</label>
              <select
                id="layout_algorithm"
                value={visualizationOptions.layout_algorithm}
                onChange={(e) => handleOptionChange('layout_algorithm', e.target.value)}
                className="border rounded p-2"
              >
                <option value="spring">弹簧布局</option>
                <option value="circular">环形布局</option>
                <option value="kamada_kawai">Kamada-Kawai布局</option>
                <option value="spectral">谱布局</option>
                <option value="shell">壳层布局</option>
                <option value="spiral">螺旋布局</option>
              </select>
            </div>
          </div>
        );
      case 'theme_analysis':
        return (
          <div className="space-y-4">
            <div className="flex flex-col">
              <label htmlFor="visualization_type" className="mb-1">可视化类型</label>
              <select
                id="visualization_type"
                value={visualizationOptions.visualization_type}
                onChange={(e) => handleOptionChange('visualization_type', e.target.value)}
                className="border rounded p-2"
              >
                <option value="radar">雷达图</option>
                <option value="heatmap">热力图</option>
                <option value="bar">柱状图</option>
              </select>
            </div>
            <div className="flex items-center">
              <input
                type="checkbox"
                id="show_intensity"
                checked={visualizationOptions.show_intensity}
                onChange={(e) => handleOptionChange('show_intensity', e.target.checked)}
                className="mr-2"
              />
              <label htmlFor="show_intensity">显示强度</label>
            </div>
          </div>
        );
      case 'dashboard':
        return (
          <div className="space-y-4">
            <div className="flex flex-col">
              <label htmlFor="layout" className="mb-1">布局</label>
              <select
                id="layout"
                value={visualizationOptions.layout}
                onChange={(e) => handleOptionChange('layout', e.target.value)}
                className="border rounded p-2"
              >
                <option value="grid">网格布局</option>
                <option value="tabs">标签页布局</option>
                <option value="flow">流式布局</option>
              </select>
            </div>
            <div className="flex flex-col">
              <label className="mb-1">包含的可视化</label>
              {visualizationTypes.slice(0, -1).map(vizType => (
                <div key={vizType.id} className="flex items-center mt-1">
                  <input
                    type="checkbox"
                    id={`viz_${vizType.id}`}
                    checked={visualizationOptions.visualizations?.includes(vizType.id)}
                    onChange={(e) => {
                      const newVisualizations = e.target.checked
                        ? [...(visualizationOptions.visualizations || []), vizType.id]
                        : (visualizationOptions.visualizations || []).filter((id: string) => id !== vizType.id);
                      handleOptionChange('visualizations', newVisualizations);
                    }}
                    className="mr-2"
                  />
                  <label htmlFor={`viz_${vizType.id}`}>{vizType.name}</label>
                </div>
              ))}
            </div>
          </div>
        );
      default:
        return null;
    }
  };

  // Ref for managing focus when error occurs
  const errorRef = useRef<HTMLDivElement>(null);

  // Effect to move focus to error message when it appears
  useEffect(() => {
    if (error && errorRef.current) {
      errorRef.current.focus();
    }
  }, [error]);

  // Handle keyboard shortcuts
  const handleKeyboardShortcuts = useCallback((e: KeyboardEvent) => {
    // Only process if no modals are open
    if (isExportDialogOpen || isShareDialogOpen) return;

    // Check if user is typing in an input field
    if (document.activeElement instanceof HTMLInputElement ||
      document.activeElement instanceof HTMLTextAreaElement ||
      document.activeElement instanceof HTMLSelectElement) {
      return;
    }

    switch (e.key) {
      case 'g':
        // Generate visualization
        if (selectedVisualization && !isGenerating && generateButtonRef.current) {
          e.preventDefault();
          generateButtonRef.current.click();
        }
        break;
      case 'e':
        // Export visualization
        if (visualizationUrl) {
          e.preventDefault();
          handleExportDialog();
        }
        break;
      case 's':
        // Share visualization
        if (visualizationUrl) {
          e.preventDefault();
          handleShareDialog();
        }
        break;
      case 'Escape':
        // Clear error message
        if (error) {
          e.preventDefault();
          setError(null);
        }
        break;
      case '1': case '2': case '3': case '4': case '5': case '6': case '7':
        // Select visualization type by number
        const index = parseInt(e.key) - 1;
        if (index >= 0 && index < visualizationTypes.length) {
          e.preventDefault();
          handleVisualizationSelect(visualizationTypes[index].id);
        }
        break;
    }
  }, [selectedVisualization, isGenerating, visualizationUrl, error, isExportDialogOpen, isShareDialogOpen]);

  // Add and remove keyboard shortcut event listener
  useEffect(() => {
    document.addEventListener('keydown', handleKeyboardShortcuts);
    return () => {
      document.removeEventListener('keydown', handleKeyboardShortcuts);
    };
  }, [handleKeyboardShortcuts]);

  return (
    <>
      {/* Skip to main content link for keyboard users */}
      <a
        ref={skipLinkRef}
        href="#main-content"
        className="sr-only focus:not-sr-only focus:absolute focus:top-4 focus:left-4 focus:z-50 focus:p-4 focus:bg-white focus:text-blue-700 focus:shadow-lg focus:rounded-md"
      >
        跳转到主要内容
      </a>

      <main className="flex-1 p-8 overflow-y-auto" role="main" aria-label="可视化工具">
        <div className="max-w-6xl mx-auto" id="main-content" ref={mainContentRef} tabIndex={-1}>
          {/* Screen reader live region for announcements */}
          <div id="viz-live-region" className="sr-only" aria-live="polite" aria-atomic="true"></div>

          <div className="flex justify-between items-center mb-6">
            <h1 className="text-3xl font-bold" id="visualization-title">可视化工具</h1>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            {/* Visualization Selection */}
            <div className="lg:col-span-1 bg-white p-6 rounded-lg shadow" role="region" aria-labelledby="viz-selection-title">
              <h2 className="text-xl font-semibold mb-4" id="viz-selection-title">选择可视化类型</h2>
              <div className="space-y-3" role="list" aria-label="可视化类型列表">
                {visualizationTypes.map((vizType, index) => (
                  <div
                    key={vizType.id}
                    className={`p-3 border rounded-md cursor-pointer transition-colors ${selectedVisualization === vizType.id
                      ? 'border-blue-500 bg-blue-50'
                      : 'border-gray-200 hover:bg-gray-50'
                      }`}
                    onClick={() => handleVisualizationSelect(vizType.id)}
                    onKeyDown={(e) => {
                      if (e.key === 'Enter' || e.key === ' ') {
                        e.preventDefault();
                        handleVisualizationSelect(vizType.id);
                      }
                    }}
                    role="button"
                    tabIndex={0}
                    aria-pressed={selectedVisualization === vizType.id}
                    aria-describedby={`viz-desc-${vizType.id}`}
                    aria-label={`选择${vizType.name}可视化`}
                  >
                    <h3 className="font-medium">{vizType.name}</h3>
                    <p className="text-sm text-gray-600" id={`viz-desc-${vizType.id}`}>{vizType.description}</p>
                  </div>
                ))}
              </div>
            </div>

            {/* Visualization Options and Preview */}
            <div className="lg:col-span-2">
              {selectedVisualization ? (
                <div className="bg-white p-6 rounded-lg shadow">
                  <h2 className="text-xl font-semibold mb-4">
                    {visualizationTypes.find(v => v.id === selectedVisualization)?.name} 选项
                  </h2>

                  {/* Options */}
                  <div className="mb-6">
                    {renderOptions()}
                    {renderAccessibilityOptions()}

                    {/* Keyboard shortcuts help */}
                    <div className="border-t border-gray-200 pt-4 mt-4">
                      <h3 className="font-medium text-lg mb-3">键盘快捷键</h3>
                      <div className="grid grid-cols-1 md:grid-cols-2 gap-2 text-sm">
                        <div className="flex items-center">
                          <kbd className="px-2 py-1 bg-gray-100 border border-gray-300 rounded mr-2">G</kbd>
                          <span>生成可视化</span>
                        </div>
                        <div className="flex items-center">
                          <kbd className="px-2 py-1 bg-gray-100 border border-gray-300 rounded mr-2">E</kbd>
                          <span>打开导出对话框</span>
                        </div>
                        <div className="flex items-center">
                          <kbd className="px-2 py-1 bg-gray-100 border border-gray-300 rounded mr-2">S</kbd>
                          <span>打开分享对话框</span>
                        </div>
                        <div className="flex items-center">
                          <kbd className="px-2 py-1 bg-gray-100 border border-gray-300 rounded mr-2">Esc</kbd>
                          <span>清除错误消息</span>
                        </div>
                        <div className="flex items-center">
                          <kbd className="px-2 py-1 bg-gray-100 border border-gray-300 rounded mr-2">1-7</kbd>
                          <span>选择可视化类型</span>
                        </div>
                        <div className="flex items-center">
                          <kbd className="px-2 py-1 bg-gray-100 border border-gray-300 rounded mr-2">Tab</kbd>
                          <span>在元素间导航</span>
                        </div>
                      </div>
                    </div>
                  </div>

                  {/* Actions */}
                  <div className="flex flex-wrap gap-3 mb-6" role="group" aria-label="可视化操作按钮">
                    <button
                      ref={generateButtonRef}
                      onClick={handleGenerateVisualization}
                      disabled={isGenerating}
                      className="bg-blue-600 hover:bg-blue-700 text-white font-semibold py-2 px-4 rounded-md disabled:bg-gray-400 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2"
                      aria-describedby={isGenerating ? "generating-status" : undefined}
                    >
                      {isGenerating ? '生成中...' : '生成可视化 (G)'}
                    </button>
                    {isGenerating && (
                      <div id="generating-status" className="sr-only">
                        正在生成可视化，请稍候
                      </div>
                    )}

                    {visualizationUrl && (
                      <>
                        <button
                          onClick={() => handleQuickExport('png')}
                          className="bg-green-600 hover:bg-green-700 text-white font-semibold py-2 px-4 rounded-md focus:outline-none focus:ring-2 focus:ring-green-500 focus:ring-offset-2"
                          aria-label="导出可视化为PNG格式"
                        >
                          导出为PNG
                        </button>
                        <button
                          onClick={() => handleQuickExport('pdf')}
                          className="bg-green-600 hover:bg-green-700 text-white font-semibold py-2 px-4 rounded-md focus:outline-none focus:ring-2 focus:ring-green-500 focus:ring-offset-2"
                          aria-label="导出可视化为PDF格式"
                        >
                          导出为PDF
                        </button>
                        <button
                          onClick={() => handleQuickExport('svg')}
                          className="bg-green-600 hover:bg-green-700 text-white font-semibold py-2 px-4 rounded-md focus:outline-none focus:ring-2 focus:ring-green-500 focus:ring-offset-2"
                          aria-label="导出可视化为SVG格式"
                        >
                          导出为SVG
                        </button>
                        <button
                          onClick={handleExportDialog}
                          className="bg-green-600 hover:bg-green-700 text-white font-semibold py-2 px-4 rounded-md focus:outline-none focus:ring-2 focus:ring-green-500 focus:ring-offset-2"
                          aria-label="打开高级导出选项对话框"
                        >
                          高级导出 (E)
                        </button>
                        <button
                          onClick={handleShareDialog}
                          className="bg-purple-600 hover:bg-purple-700 text-white font-semibold py-2 px-4 rounded-md focus:outline-none focus:ring-2 focus:ring-purple-500 focus:ring-offset-2"
                          aria-label="打开分享选项对话框"
                        >
                          分享 (S)
                        </button>
                      </>
                    )}
                  </div>

                  {/* Error message */}
                  {error && (
                    <div
                      ref={errorRef}
                      className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded mb-6"
                      role="alert"
                      aria-live="assertive"
                      tabIndex={0}
                    >
                      <h3 className="font-medium">错误</h3>
                      <p>{error}</p>
                      <button
                        onClick={() => setError(null)}
                        className="mt-2 text-sm text-red-700 hover:text-red-900 underline focus:outline-none focus:ring-2 focus:ring-red-500 rounded"
                        aria-label="关闭错误消息"
                      >
                        关闭
                      </button>
                    </div>
                  )}

                  {/* Visualization preview */}
                  {visualizationUrl && (
                    <div className="border rounded-md p-2" role="region" aria-labelledby="viz-preview-title">
                      <h3 className="text-lg font-medium mb-2" id="viz-preview-title">预览</h3>
                      <div id="viz-description-text" className="sr-only">
                        {`${novel?.title || '未知小说'}的${visualizationTypes.find(v => v.id === selectedVisualization)?.name}可视化图表，使用${colorSchemes[visualizationOptions.color_scheme as ColorSchemeKey].name}色彩方案${visualizationOptions.use_patterns ? '，包含图案' : ''}${visualizationOptions.use_labels ? '，包含文本标签' : ''}${visualizationOptions.use_symbols ? '，包含符号' : ''}`}
                      </div>
                      {visualizationTypes.find(v => v.id === selectedVisualization)?.type === 'image' ? (
                        <img
                          src={visualizationUrl}
                          alt={`${novel?.title || '未知小说'}的${visualizationTypes.find(v => v.id === selectedVisualization)?.name}可视化图表，显示了小说的相关数据和结构信息`}
                          className="max-w-full h-auto"
                          role="img"
                          aria-describedby="viz-description-text"
                        />
                      ) : (
                        <iframe
                          src={visualizationUrl}
                          title={`${novel?.title || '未知小说'}的${visualizationTypes.find(v => v.id === selectedVisualization)?.name}交互式仪表盘`}
                          className="w-full h-[600px] border-0"
                          aria-label={`${novel?.title || '未知小说'}的${visualizationTypes.find(v => v.id === selectedVisualization)?.name}交互式可视化`}
                        />
                      )}
                      <div id="viz-description-details" className="sr-only">
                        这是一个{visualizationTypes.find(v => v.id === selectedVisualization)?.name}可视化，
                        展示了小说《{novel?.title || '未知小说'}》的相关数据。
                        {visualizationTypes.find(v => v.id === selectedVisualization)?.description}
                      </div>
                    </div>
                  )}
                </div>
              ) : (
                <div className="bg-white p-6 rounded-lg shadow flex flex-col items-center justify-center h-full">
                  <p className="text-gray-500 text-lg">请从左侧选择一种可视化类型</p>
                </div>
              )}
            </div>
          </div>
        </div>

        {/* Export Dialog */}
        <VisualizationExportDialog
          isOpen={isExportDialogOpen}
          onClose={() => setIsExportDialogOpen(false)}
          onExport={handleExportWithOptions}
          visualizationType={selectedVisualization || ''}
          title={`${novel?.title || '未知小说'} - ${visualizationTypes.find(v => v.id === selectedVisualization)?.name || ''}`}
          isExporting={isExporting}
        />

        {/* Share Dialog */}
        <VisualizationShareDialog
          isOpen={isShareDialogOpen}
          onClose={() => setIsShareDialogOpen(false)}
          onShare={handleShareWithOptions}
          visualizationType={selectedVisualization || ''}
          title={`${novel?.title || '未知小说'} - ${visualizationTypes.find(v => v.id === selectedVisualization)?.name || ''}`}
          isSharing={isSharing}
          shareUrl={shareUrl || undefined}
        />
      </main>
    </>
  );

}
