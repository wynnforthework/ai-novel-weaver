import React from 'react';

const FormField = ({ fieldKey, value, onUpdate, path }: { fieldKey: string, value: any, onUpdate: (path: string[], value: any) => void, path: string[] }) => {
    const currentPath = [...path, fieldKey];
    const label = fieldKey.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());

    if (typeof value === 'string' || typeof value === 'number') {
        return (
            <div className="mb-2">
                <label className="block text-sm font-medium text-gray-700 capitalize">{label}</label>
                <input
                    type={typeof value === 'number' ? 'number' : 'text'}
                    value={value}
                    onChange={(e) => onUpdate(currentPath, typeof value === 'number' ? parseFloat(e.target.value) || 0 : e.target.value)}
                    className="mt-1 block w-full px-3 py-2 bg-white border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500 sm:text-sm"
                />
            </div>
        );
    }

    if (Array.isArray(value)) {
        // This is a simplified version and handles only arrays of strings for now.
        return (
            <div className="mb-2">
                <label className="block text-sm font-medium text-gray-700 capitalize">{label}</label>
                {value.map((item, index) => (
                    <div key={index} className="flex items-center mt-1">
                        <input
                            type="text"
                            value={item}
                            onChange={(e) => {
                                const newArr = [...value];
                                newArr[index] = e.target.value;
                                onUpdate(currentPath, newArr);
                            }}
                            className="block w-full px-3 py-2 bg-white border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500 sm:text-sm"
                        />
                    </div>
                ))}
            </div>
        );
    }
    
    if (typeof value === 'object' && value !== null) {
        return (
            <div className="p-2 border rounded-md mt-2">
                <h4 className="text-md font-semibold text-gray-800 capitalize">{label}</h4>
                <div className="pl-2 border-l-2 mt-2">
                    {Object.entries(value).map(([key, val]) => (
                        <FormField key={key} fieldKey={key} value={val} onUpdate={onUpdate} path={currentPath} />
                    ))}
                </div>
            </div>
        );
    }

    return null;
};


export const ConfigForm = ({ config, onConfigChange }: { config: object, onConfigChange: (newConfig: object) => void }) => {
    
    const handleUpdate = (path: string[], value: any) => {
        const newConfig = JSON.parse(JSON.stringify(config)); // Deep copy
        let current = newConfig;
        for (let i = 0; i < path.length - 1; i++) {
            current = current[path[i]];
        }
        current[path[path.length - 1]] = value;
        onConfigChange(newConfig);
    };

    return (
        <div className="space-y-4 overflow-y-auto h-full pr-2">
            {Object.entries(config).map(([key, value]) => (
                <FormField key={key} fieldKey={key} value={value} onUpdate={handleUpdate} path={[]} />
            ))}
        </div>
    );
}; 