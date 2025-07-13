import React from 'react';

type ConfigValue = string | number | boolean | ConfigObject | Array<string | number | ConfigObject>;
interface ConfigObject {
  [key: string]: ConfigValue;
}

const specialFields: Record<string, string[]> = {
  narrative_perspective: ["第一人称", "第三人称"],
  writing_style: ["玄幻", "奇幻", "武侠", "仙侠", "都市", "现实", "军事", "历史", "游戏", "体育", "科幻", "诸天无限", "悬疑", "轻小说"],
};

const getNewItemForArray = (key: string) => {
  if (key === 'antagonists') {
    return { name: 'New Antagonist', antagonist_type: 'Type', conflict_point: 'Conflict' };
  }
  if (key === 'supporting_characters') {
    return { role: 'New Role', relation_to_protagonist: 'Relation' };
  }
  // Default for simple string arrays
  return '';
};

const renderField = (
  label: string,
  path: string[],
  value: any,
  onUpdate: (path: string[], value: any) => void
) => {
  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement | HTMLSelectElement>) => {
    onUpdate(path, e.target.value);
  };

  const fieldKey = path[path.length - 1];

  // --- RENDER DROPDOWNS ---
  if (specialFields[fieldKey]) {
    return (
      <div className="mb-4">
        <label className="block text-gray-800 font-semibold mb-1">{label}</label>
        <select
          value={value}
          onChange={handleInputChange}
          className="w-full p-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 bg-white"
        >
          {specialFields[fieldKey].map(option => (
            <option key={option} value={option}>{option}</option>
          ))}
        </select>
      </div>
    );
  }

  // --- RENDER ARRAYS (SIMPLE AND OBJECT) ---
  if (Array.isArray(value)) {
    const handleArrayItemChange = (index: number, subKey: string, e: React.ChangeEvent<HTMLInputElement>) => {
      const newArr = JSON.parse(JSON.stringify(value));
      newArr[index][subKey] = e.target.value;
      onUpdate(path, newArr);
    };

    const handleSimpleArrayChange = (index: number, e: React.ChangeEvent<HTMLInputElement>) => {
      const newArr = [...value];
      newArr[index] = e.target.value;
      onUpdate(path, newArr);
    };

    const addArrayItem = () => {
      const newItem = getNewItemForArray(fieldKey);
      const newArr = [...value, newItem];
      onUpdate(path, newArr);
    };

    const removeArrayItem = (index: number) => {
      const newArr = value.filter((_, i) => i !== index);
      onUpdate(path, newArr);
    };

    const isObjectArray = value.length > 0 && typeof value[0] === 'object' && value[0] !== null;

    return (
       <div className="mb-4">
        <label className="block text-gray-800 font-semibold mb-2">{label}</label>
        {value.map((item, index) => (
          <div key={index} className="flex items-start mb-3 p-3 border border-gray-200 rounded-lg bg-gray-50/50">
            {isObjectArray ? (
              <div className="flex-grow">
                {Object.entries(item).map(([subKey, subValue]) => (
                  <div key={subKey} className="mb-2 last:mb-0">
                    <label className="text-sm font-medium text-gray-600 block mb-1">{subKey.replace(/_/g, ' ')}</label>
                    <input
                      type="text"
                      value={subValue as string}
                      onChange={(e) => handleArrayItemChange(index, subKey, e)}
                      className="w-full p-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
                    />
                  </div>
                ))}
              </div>
            ) : (
              <input
                type="text"
                value={item}
                onChange={(e) => handleSimpleArrayChange(index, e)}
                className="flex-grow p-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            )}
            <button onClick={() => removeArrayItem(index)} className="ml-3 mt-1 text-red-500 hover:text-red-700 font-bold text-xl"> - </button>
          </div>
        ))}
        <button onClick={addArrayItem} className="mt-1 text-sm text-blue-600 hover:text-blue-800">+ Add Item to {label}</button>
      </div>
    );
  }

  // --- RENDER TEXTAREA OR INPUT ---
  const isTextArea = typeof value === 'string' && value.length > 60;
  return (
    <div className="mb-4">
      <label className="block text-gray-800 font-semibold mb-1">{label}</label>
      {isTextArea ? (
        <textarea
            value={value}
            onChange={handleInputChange}
            rows={4}
            className="w-full p-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
        />
      ) : (
         <input
            type={typeof value === 'number' ? 'number' : 'text'}
            value={value}
            onChange={handleInputChange}
            className="w-full p-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
        />
      )}
    </div>
  );
};

const renderSection = (
  title: string,
  config: ConfigObject,
  path: string[],
  onUpdate: (path: string[], value: any) => void
) => {
  const formatTitle = (text: string) => {
    return text.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());
  };

  return (
    <fieldset key={path.join('.')} className="mb-6 p-4 border border-gray-200 rounded-lg bg-white shadow-sm">
      <legend className="text-lg font-bold text-gray-900 px-2">{formatTitle(title)}</legend>
      <div className="grid grid-cols-1 gap-y-2 pt-2">
        {Object.entries(config).map(([key, value]) => {
          const currentPath = [...path, key];
          if (typeof value === 'object' && value !== null && !Array.isArray(value)) {
            return (
              <div key={key}>
                {renderSection(key, value as ConfigObject, currentPath, onUpdate)}
              </div>
            );
          } else {
            return (
                <div key={key}>
                 {renderField(formatTitle(key), currentPath, value, onUpdate)}
                </div>
            );
          }
        })}
      </div>
    </fieldset>
  );
};

export const ConfigForm = ({ config, onConfigChange }: { config: object, onConfigChange: (newConfig: object) => void }) => {
    const handleUpdate = (path: string[], value: any) => {
        const newConfig = JSON.parse(JSON.stringify(config));
        
        let current: any = newConfig;
        for (let i = 0; i < path.length - 1; i++) {
            current = current[path[i]];
        }
        
        let originalValue: any = config;
        for (const key of path) {
          if (originalValue && typeof originalValue === 'object' && key in originalValue) {
            originalValue = (originalValue as any)[key];
          } else {
            originalValue = undefined;
            break;
          }
        }

        if (typeof originalValue === 'number') {
            current[path[path.length - 1]] = parseFloat(value) || 0;
        } else {
            current[path[path.length - 1]] = value;
        }

        onConfigChange(newConfig);
    };

    return (
        <div className="bg-gray-50 p-1">
             {Object.entries(config).map(([key, value]) => {
                if(typeof value === 'object' && value !== null && !Array.isArray(value)){
                    return renderSection(key, value as ConfigObject, [key], handleUpdate)
                }
                return null;
            })}
        </div>
    );
}; 