import { useState, useEffect } from 'react';
import { HiCheck, HiX, HiLockClosed } from 'react-icons/hi';

interface Tool {
  id: number;
  name: string;
  description: string;
  category: string;
  is_active: boolean;
  requires_auth: boolean;
}

const ToolCard = ({ tool, onToggle }: { tool: Tool; onToggle: (id: number) => void }) => {
  return (
    <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-4">
      <div className="flex items-start justify-between">
        <div>
          <h3 className="text-sm font-medium text-gray-900 flex items-center">
            {tool.name}
            {tool.requires_auth && (
              <HiLockClosed className="w-4 h-4 ml-1 text-gray-400" />
            )}
          </h3>
          <p className="mt-1 text-sm text-gray-500">{tool.description}</p>
          <span className="mt-2 inline-block px-2 py-1 text-xs font-medium rounded-full bg-gray-100 text-gray-700">
            {tool.category}
          </span>
        </div>
        <button
          onClick={() => onToggle(tool.id)}
          className={`p-2 rounded-full ${
            tool.is_active
              ? 'bg-green-100 text-green-600'
              : 'bg-gray-100 text-gray-400'
          }`}
        >
          {tool.is_active ? (
            <HiCheck className="w-5 h-5" />
          ) : (
            <HiX className="w-5 h-5" />
          )}
        </button>
      </div>
    </div>
  );
};

export const ToolsManager = () => {
  const [tools, setTools] = useState<Tool[]>([]);
  const [filter, setFilter] = useState('all');
  const [search, setSearch] = useState('');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchTools();
  }, []);

  const fetchTools = async () => {
    try {
      const response = await fetch('/api/tools');
      const data = await response.json();
      setTools(data);
    } catch (error) {
      console.error('Error fetching tools:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleToggle = async (id: number) => {
    try {
      const response = await fetch(`/api/tools/${id}/toggle`, {
        method: 'POST',
      });
      if (response.ok) {
        setTools((prev) =>
          prev.map((tool) =>
            tool.id === id ? { ...tool, is_active: !tool.is_active } : tool
          )
        );
      }
    } catch (error) {
      console.error('Error toggling tool:', error);
    }
  };

  const categories = ['all', ...new Set(tools.map((tool) => tool.category))];

  const filteredTools = tools.filter((tool) => {
    const matchesFilter = filter === 'all' || tool.category === filter;
    const matchesSearch = tool.name
      .toLowerCase()
      .includes(search.toLowerCase()) ||
      tool.description.toLowerCase().includes(search.toLowerCase());
    return matchesFilter && matchesSearch;
  });

  if (loading) {
    return (
      <div className="flex items-center justify-center h-full">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600" />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div className="flex-1">
          <input
            type="text"
            placeholder="Search tools..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
          />
        </div>
        <div className="flex items-center space-x-2 overflow-x-auto">
          {categories.map((category) => (
            <button
              key={category}
              onClick={() => setFilter(category)}
              className={`px-4 py-2 rounded-lg text-sm font-medium ${
                filter === category
                  ? 'bg-primary-100 text-primary-900'
                  : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
              }`}
            >
              {category.charAt(0).toUpperCase() + category.slice(1)}
            </button>
          ))}
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {filteredTools.map((tool) => (
          <ToolCard key={tool.id} tool={tool} onToggle={handleToggle} />
        ))}
      </div>
    </div>
  );
};