import Link from 'next/link';

interface HeaderProps {
  onNewNovelClick: () => void;
}

export default function Header({ onNewNovelClick }: HeaderProps) {
  return (
    <header className="bg-white border-b border-gray-200 px-6 py-3 flex justify-between items-center">
      <div className="flex items-center space-x-8">
        <h1 className="text-xl font-bold">AI小说创作助手</h1>
        <nav className="flex items-center space-x-6 text-sm font-medium text-gray-600">
          <Link href="#" className="hover:text-blue-600">首页</Link>
          <Link href="#" className="hover:text-blue-600">我的作品</Link>
          <Link href="#" className="hover:text-blue-600">灵感库</Link>
          <Link href="#" className="hover:text-blue-600">设置</Link>
        </nav>
      </div>
      <div className="flex items-center space-x-4">
        <button 
          onClick={onNewNovelClick}
          className="bg-blue-600 hover:bg-blue-700 text-white text-sm font-semibold py-2 px-4 rounded-md"
        >
          新建小说
        </button>
        <div className="h-8 w-8 bg-gray-300 rounded-full" />
      </div>
    </header>
  );
} 