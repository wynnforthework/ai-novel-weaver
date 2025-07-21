'use client';

import React, { useState, useEffect } from 'react';
import AutoNovelModal from './AutoNovelModal';
import OnboardingGuide from './OnboardingGuide';

interface GlobalModalsProps {
  children: React.ReactNode;
}

export function GlobalModals({ children }: GlobalModalsProps) {
  const [showAutoNovelModal, setShowAutoNovelModal] = useState(false);
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [showOnboardingGuide, setShowOnboardingGuide] = useState(false);
  const [isCreating, setIsCreating] = useState(false);

  // 监听导航栏的自定义事件
  useEffect(() => {
    const handleOpenAutoNovelModal = () => {
      setShowAutoNovelModal(true);
    };

    const handleOpenCreateNovelModal = () => {
      setShowCreateModal(true);
    };

    const handleOpenOnboardingGuide = () => {
      setShowOnboardingGuide(true);
    };

    window.addEventListener('openAutoNovelModal', handleOpenAutoNovelModal);
    window.addEventListener('openCreateNovelModal', handleOpenCreateNovelModal);
    window.addEventListener('openOnboardingGuide', handleOpenOnboardingGuide);

    return () => {
      window.removeEventListener('openAutoNovelModal', handleOpenAutoNovelModal);
      window.removeEventListener('openCreateNovelModal', handleOpenCreateNovelModal);
      window.removeEventListener('openOnboardingGuide', handleOpenOnboardingGuide);
    };
  }, []);

  // 创建新小说的处理函数
  const handleCreateNovel = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setIsCreating(true);

    const formData = new FormData(event.currentTarget);
    const title = formData.get('title') as string;
    const summary = formData.get('summary') as string;

    try {
      const response = await fetch('http://localhost:8000/api/v1/novels/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          title,
          summary,
          content: '',
          version: 1
        }),
      });

      if (response.ok) {
        const newNovel = await response.json();
        console.log('Novel created:', newNovel);
        setShowCreateModal(false);
        
        // 跳转到新创建的小说工作台
        window.location.href = `/?view=workbench&novelId=${newNovel.id}`;
      } else {
        throw new Error('Failed to create novel');
      }
    } catch (error) {
      console.error('Error creating novel:', error);
      alert('创建小说失败，请重试');
    } finally {
      setIsCreating(false);
    }
  };

  return (
    <>
      {children}
      
      {/* 新建小说模态框 */}
      {showCreateModal && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg p-6 w-full max-w-md mx-4">
            <h3 className="text-xl font-bold text-gray-800 mb-4">创建新小说</h3>
            
            <form onSubmit={handleCreateNovel} className="space-y-4">
              <div>
                <label htmlFor="title" className="block text-sm font-medium text-gray-700 mb-1">
                  小说标题
                </label>
                <input
                  type="text"
                  id="title"
                  name="title"
                  required
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                  placeholder="请输入小说标题"
                />
              </div>
              
              <div>
                <label htmlFor="summary" className="block text-sm font-medium text-gray-700 mb-1">
                  小说简介
                </label>
                <textarea
                  id="summary"
                  name="summary"
                  rows={3}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                  placeholder="请输入小说简介"
                />
              </div>
              
              <div className="flex justify-end space-x-3 pt-4">
                <button
                  type="button"
                  onClick={() => setShowCreateModal(false)}
                  className="px-4 py-2 text-gray-600 border border-gray-300 rounded-md hover:bg-gray-50"
                  disabled={isCreating}
                >
                  取消
                </button>
                <button
                  type="submit"
                  className="px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 disabled:opacity-50"
                  disabled={isCreating}
                >
                  {isCreating ? '创建中...' : '创建'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* 一键写小说模态框 */}
      {showAutoNovelModal && (
        <AutoNovelModal
          isOpen={showAutoNovelModal}
          onClose={() => setShowAutoNovelModal(false)}
          onNovelCreated={(novelId: number) => {
            setShowAutoNovelModal(false);
            window.location.href = `/?view=workbench&novelId=${novelId}`;
          }}
        />
      )}

      {/* 新手帮助引导 */}
      {showOnboardingGuide && (
        <OnboardingGuide
          isOpen={showOnboardingGuide}
          onClose={() => setShowOnboardingGuide(false)}
          onComplete={() => setShowOnboardingGuide(false)}
        />
      )}
    </>
  );
}
