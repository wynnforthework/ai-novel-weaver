import Link from 'next/link';

interface HeaderProps {
  onNavigate: (view: 'home' | 'works' | 'inspirations') => void;
}

export default function Header({ onNavigate }: HeaderProps) {
  return (
    <header className="bg-white border-b border-gray-200 px-6 py-3 flex justify-between items-center">
      <div className="flex items-center space-x-8">
        <h1 className="text-xl font-bold">AI小说创作助手</h1>
        <nav className="flex items-center space-x-6 text-sm font-medium text-gray-600">
          <button onClick={() => onNavigate('home')} className="hover:text-blue-600">首页</button>
          <button onClick={() => onNavigate('works')} className="hover:text-blue-600">我的作品</button>
          <button onClick={() => onNavigate('inspirations')} className="hover:text-blue-600">灵感库</button>
        </nav>
      </div>
    </header>
  );
} 