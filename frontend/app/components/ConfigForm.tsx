import React from 'react';

// A more specific type for our config object
type ConfigValue = string | number | boolean | ConfigObject | Array<string | number | ConfigObject>;
interface ConfigObject {
  [key: string]: ConfigValue;
}


const renderField = (
  label: string,
  path: string[],
  value: any,
  onUpdate: (path: string[], value: any) => void
) => {

  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>) => {
    onUpdate(path, e.target.value);
  };
  
  const handleArrayChange = (index: number, e: React.ChangeEvent<HTMLInputElement>) => {
      const newArr = [...(value as any[])];
      newArr[index] = e.target.value;
      onUpdate(path, newArr);
  };

  const addArrayItem = () => {
    const newArr = [...(value as any[]), '']; // Add a new empty string
    onUpdate(path, newArr);
  };

  const removeArrayItem = (index: number) => {
    const newArr = (value as any[]).filter((_, i) => i !== index);
    onUpdate(path, newArr);
  };


  if (Array.isArray(value)) {
    return (
       <div className="mb-4">
        <label className="block text-gray-800 font-semibold mb-2">{label}</label>
        {value.map((item, index) => (
          <div key={index} className="flex items-center mb-2">
            <input
              type="text"
              value={item}
              onChange={(e) => handleArrayChange(index, e)}
              className="flex-grow p-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
             <button onClick={() => removeArrayItem(index)} className="ml-2 text-red-500 hover:text-red-700 font-bold"> - </button>
          </div>
        ))}
         <button onClick={addArrayItem} className="mt-1 text-sm text-blue-600 hover:text-blue-800">+ Add Item</button>
      </div>
    )
  }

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
  )
}

const renderSection = (
  title: string,
  config: ConfigObject,
  path: string[],
  onUpdate: (path: string[], value: any) => void
) => {

  const formatTitle = (text: string) => {
    return text.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());
  }

  return (
    <fieldset key={path.join('.')} className="mb-6 p-4 border border-gray-200 rounded-lg bg-white shadow-sm">
      <legend className="text-lg font-bold text-gray-900 px-2">{formatTitle(title)}</legend>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-x-6 gap-y-2 pt-2">
        {Object.entries(config).map(([key, value]) => {
          const currentPath = [...path, key];
          if (typeof value === 'object' && value !== null && !Array.isArray(value)) {
            // Render nested sections recursively
            return (
              <div key={key} className="md:col-span-2">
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
        
        // Convert to number if original was a number
        const originalValue = path.reduce((acc: any, key) => (acc && acc[key] !== undefined) ? acc[key] : undefined, config);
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
                if(typeof value === 'object' && value !== null){
                    return renderSection(key, value as ConfigObject, [key], handleUpdate)
                }
                return null;
            })}
        </div>
    );
}; 