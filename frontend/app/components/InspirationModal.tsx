import React, { useState } from 'react';

interface InspirationModalProps {
    isOpen: boolean;
    onClose: () => void;
    onSubmit: (idea: string) => void;
    isSubmitting: boolean;
}

export default function InspirationModal({ isOpen, onClose, onSubmit, isSubmitting }: InspirationModalProps) {
    const [idea, setIdea] = useState('');

    if (!isOpen) return null;

    const handleSubmit = (e: React.FormEvent) => {
        e.preventDefault();
        if (idea.trim()) {
            onSubmit(idea);
        } else {
            alert('请输入您的灵感或想法。');
        }
    };

    return (
        <div className="fixed inset-0 bg-black bg-opacity-50 z-50 flex justify-center items-center">
            <div className="bg-white rounded-lg p-8 w-full max-w-2xl">
                <h2 className="text-2xl font-bold mb-6">灵感生成</h2>
                <form onSubmit={handleSubmit}>
                    <div className="mb-4">
                        <label htmlFor="idea" className="block text-sm font-medium text-gray-700 mb-1">
                            你的核心想法
                        </label>
                        <textarea
                            id="idea"
                            value={idea}
                            onChange={(e) => setIdea(e.target.value)}
                            rows={8}
                            className="w-full p-2 border border-gray-300 rounded-md"
                            placeholder="输入一个简单的概念、一个人物、一个场景或者一句话，AI将为您扩展成一个完整的小说大纲。例如：“一个程序员在修复一个上古代码bug时，意外释放了一个数字神明。”"
                        />
                    </div>
                    <div className="flex justify-end space-x-4">
                        <button type="button" onClick={onClose} className="px-4 py-2 bg-gray-200 rounded-md hover:bg-gray-300" disabled={isSubmitting}>
                            取消
                        </button>
                        <button type="submit" className="px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700" disabled={isSubmitting}>
                            {isSubmitting ? '生成中...' : '生成大纲'}
                        </button>
                    </div>
                </form>
            </div>
        </div>
    );
} 