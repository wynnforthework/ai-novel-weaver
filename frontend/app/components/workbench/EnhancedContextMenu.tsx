import React from 'react';

interface MenuItem {
  id: string;
  label: string;
  icon: string;
  onClick: () => void;
  disabled?: boolean;
  separator?: boolean;
}

interface EnhancedContextMenuProps {
  x: number;
  y: number;
  items: MenuItem[];
  onClose: () => void;
  visible: boolean;
}

export default function EnhancedContextMenu({ 
  x, 
  y, 
  items, 
  onClose, 
  visible 
}: EnhancedContextMenuProps) {
  if (!visible) return null;

  return (
    <>
      {/* 背景遮罩 */}
      <div 
        className="fixed inset-0 z-40"
        onClick={onClose}
      />
      
      {/* 菜单 */}
      <div
        className="fixed z-50 bg-white border border-gray-200 rounded-lg shadow-lg py-2 min-w-48"
        style={{ 
          left: x, 
          top: y,
          maxHeight: '300px',
          overflowY: 'auto'
        }}
      >
        {items.map((item, index) => (
          <React.Fragment key={item.id}>
            {item.separator && index > 0 && (
              <div className="border-t border-gray-100 my-1" />
            )}
            <button
              onClick={() => {
                if (!item.disabled) {
                  item.onClick();
                  onClose();
                }
              }}
              disabled={item.disabled}
              className={`w-full text-left px-4 py-2 text-sm flex items-center space-x-3 transition-colors ${
                item.disabled
                  ? 'text-gray-400 cursor-not-allowed'
                  : 'text-gray-700 hover:bg-gray-100'
              }`}
            >
              <span className="text-base">{item.icon}</span>
              <span>{item.label}</span>
            </button>
          </React.Fragment>
        ))}
      </div>
    </>
  );
}
