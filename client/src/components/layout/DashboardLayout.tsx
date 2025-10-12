import { useNavigate } from 'react-router-dom';
import { IconType } from 'react-icons';
import { 
  HiOutlineHome,
  HiOutlineCog,
  HiOutlineCollection,
  HiOutlineChartBar,
  HiOutlineTerminal
} from 'react-icons/hi';

interface SidebarItemProps {
  icon: IconType;
  label: string;
  path: string;
  active?: boolean;
}

const SidebarItem = ({ icon: Icon, label, path, active }: SidebarItemProps) => {
  const navigate = useNavigate();

  return (
    <button
      onClick={() => navigate(path)}
      className={`w-full flex items-center px-4 py-3 text-sm font-medium rounded-lg transition-colors ${
        active
          ? 'bg-primary-100 text-primary-900'
          : 'text-gray-600 hover:bg-gray-100'
      }`}
    >
      <Icon className="w-5 h-5 mr-3" />
      {label}
    </button>
  );
};

export const DashboardLayout = ({ children }: { children: React.ReactNode }) => {
  const sidebarItems = [
    { icon: HiOutlineHome, label: 'Dashboard', path: '/' },
    { icon: HiOutlineCollection, label: 'Tools', path: '/tools' },
    { icon: HiOutlineChartBar, label: 'Analytics', path: '/analytics' },
    { icon: HiOutlineTerminal, label: 'Console', path: '/console' },
    { icon: HiOutlineCog, label: 'Settings', path: '/settings' },
  ];

  return (
    <div className="flex h-screen bg-gray-50">
      {/* Sidebar */}
      <aside className="w-64 bg-white border-r border-gray-200 p-4">
        <div className="flex items-center mb-8">
          <span className="text-xl font-bold text-primary-900">LAG</span>
        </div>
        <nav className="space-y-1">
          {sidebarItems.map((item) => (
            <SidebarItem key={item.path} {...item} />
          ))}
        </nav>
      </aside>

      {/* Main content */}
      <main className="flex-1 overflow-auto">
        <div className="container mx-auto px-6 py-8">
          {children}
        </div>
      </main>
    </div>
  );
};