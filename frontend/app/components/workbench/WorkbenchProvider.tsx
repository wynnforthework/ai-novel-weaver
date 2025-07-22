import React, { createContext, useContext, useReducer, useEffect } from 'react';
import { Novel, Chapter } from '../VisualizationView';

// 定义状态类型
interface WorkbenchState {
  novel: Novel | null;
  selectedChapter: Chapter | null;
  currentStage: string;
  isLoading: boolean;
  error: string | null;
  aiAssistant: {
    isOpen: boolean;
    messages: Array<{role: string, content: string}>;
    isThinking: boolean;
  };
  ui: {
    leftPanelCollapsed: boolean;
    rightPanelCollapsed: boolean;
    theme: 'light' | 'dark';
  };
}

// 定义动作类型
type WorkbenchAction = 
  | { type: 'SET_NOVEL'; payload: Novel }
  | { type: 'SET_SELECTED_CHAPTER'; payload: Chapter | null }
  | { type: 'SET_CURRENT_STAGE'; payload: string }
  | { type: 'SET_LOADING'; payload: boolean }
  | { type: 'SET_ERROR'; payload: string | null }
  | { type: 'TOGGLE_AI_ASSISTANT' }
  | { type: 'ADD_AI_MESSAGE'; payload: {role: string, content: string} }
  | { type: 'SET_AI_THINKING'; payload: boolean }
  | { type: 'TOGGLE_LEFT_PANEL' }
  | { type: 'TOGGLE_RIGHT_PANEL' }
  | { type: 'SET_THEME'; payload: 'light' | 'dark' }
  | { type: 'RESET_STATE' }; // 新增：重置状态

// 初始状态
const initialState: WorkbenchState = {
  novel: null,
  selectedChapter: null,
  currentStage: 'content_creation',
  isLoading: false,
  error: null,
  aiAssistant: {
    isOpen: false,
    messages: [],
    isThinking: false
  },
  ui: {
    leftPanelCollapsed: false,
    rightPanelCollapsed: false,
    theme: 'light'
  }
};

// Reducer
function workbenchReducer(state: WorkbenchState, action: WorkbenchAction): WorkbenchState {
  switch (action.type) {
    case 'SET_NOVEL':
      return { 
        ...state, 
        novel: action.payload,
        // 切换小说时重置相关状态
        selectedChapter: null,
        error: null
      };
    case 'RESET_STATE':
      return {
        ...initialState,
        ui: state.ui // 保留UI设置
      };
    case 'SET_SELECTED_CHAPTER':
      return { ...state, selectedChapter: action.payload };
    case 'SET_CURRENT_STAGE':
      return { ...state, currentStage: action.payload };
    case 'SET_LOADING':
      return { ...state, isLoading: action.payload };
    case 'SET_ERROR':
      return { ...state, error: action.payload };
    case 'TOGGLE_AI_ASSISTANT':
      return { 
        ...state, 
        aiAssistant: { 
          ...state.aiAssistant, 
          isOpen: !state.aiAssistant.isOpen 
        } 
      };
    case 'ADD_AI_MESSAGE':
      return {
        ...state,
        aiAssistant: {
          ...state.aiAssistant,
          messages: [...state.aiAssistant.messages, action.payload]
        }
      };
    case 'SET_AI_THINKING':
      return {
        ...state,
        aiAssistant: {
          ...state.aiAssistant,
          isThinking: action.payload
        }
      };
    case 'TOGGLE_LEFT_PANEL':
      return {
        ...state,
        ui: { ...state.ui, leftPanelCollapsed: !state.ui.leftPanelCollapsed }
      };
    case 'TOGGLE_RIGHT_PANEL':
      return {
        ...state,
        ui: { ...state.ui, rightPanelCollapsed: !state.ui.rightPanelCollapsed }
      };
    case 'SET_THEME':
      return {
        ...state,
        ui: { ...state.ui, theme: action.payload }
      };
      
    default:
      return state;
  }
}

// Context
const WorkbenchContext = createContext<{
  state: WorkbenchState;
  dispatch: React.Dispatch<WorkbenchAction>;
} | null>(null);

// Provider组件
export function WorkbenchProvider({ children }: { children: React.ReactNode }) {
  const [state, dispatch] = useReducer(workbenchReducer, initialState);

  // 持久化UI设置
  useEffect(() => {
    const savedSettings = localStorage.getItem('workbench-ui-settings');
    if (savedSettings) {
      try {
        const settings = JSON.parse(savedSettings);
        if (settings.theme) {
          dispatch({ type: 'SET_THEME', payload: settings.theme });
        }
      } catch (error) {
        console.error('Failed to load UI settings:', error);
      }
    }
  }, []);

  // 保存UI设置
  useEffect(() => {
    const settings = {
      theme: state.ui.theme,
      leftPanelCollapsed: state.ui.leftPanelCollapsed,
      rightPanelCollapsed: state.ui.rightPanelCollapsed
    };
    localStorage.setItem('workbench-ui-settings', JSON.stringify(settings));
  }, [state.ui]);

  return (
    <WorkbenchContext.Provider value={{ state, dispatch }}>
      {children}
    </WorkbenchContext.Provider>
  );
}

// Hook
export function useWorkbench() {
  const context = useContext(WorkbenchContext);
  if (!context) {
    throw new Error('useWorkbench must be used within a WorkbenchProvider');
  }
  return context;
}
