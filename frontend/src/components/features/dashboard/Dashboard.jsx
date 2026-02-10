/**
 * Dashboard Component
 * Overview of tasks and projects
 */

import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { taskAPI } from '../../../services/api';
import { useAuthStore } from '../../../store/authStore';

export default function Dashboard() {
  const [tasks, setTasks] = useState([]);
  const [stats, setStats] = useState({ total: 0, todo: 0, inProgress: 0, done: 0 });
  const user = useAuthStore((state) => state.user);
  
  useEffect(() => {
    loadTasks();
  }, []);
  
  const loadTasks = async () => {
    try {
      const response = await taskAPI.getAll();
      const allTasks = response.data;
      setTasks(allTasks.slice(0, 5)); // Latest 5 tasks
      
      setStats({
        total: allTasks.length,
        todo: allTasks.filter(t => t.status === 'todo').length,
        inProgress: allTasks.filter(t => t.status === 'in_progress').length,
        done: allTasks.filter(t => t.status === 'done').length,
      });
    } catch (error) {
      console.error('Failed to load tasks:', error);
    }
  };
  
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-gray-900">Dashboard</h1>
        <p className="mt-2 text-gray-600">Welcome back, {user?.full_name || user?.email}!</p>
      </div>
      
      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        <div className="card">
          <h3 className="text-sm font-medium text-gray-500">Total Tasks</h3>
          <p className="mt-2 text-3xl font-semibold text-gray-900">{stats.total}</p>
        </div>
        
        <div className="card">
          <h3 className="text-sm font-medium text-gray-500">To Do</h3>
          <p className="mt-2 text-3xl font-semibold text-blue-600">{stats.todo}</p>
        </div>
        
        <div className="card">
          <h3 className="text-sm font-medium text-gray-500">In Progress</h3>
          <p className="mt-2 text-3xl font-semibold text-yellow-600">{stats.inProgress}</p>
        </div>
        
        <div className="card">
          <h3 className="text-sm font-medium text-gray-500">Done</h3>
          <p className="mt-2 text-3xl font-semibold text-green-600">{stats.done}</p>
        </div>
      </div>
      
      {/* Recent Tasks */}
      <div className="card">
        <div className="flex justify-between items-center mb-4">
          <h2 className="text-xl font-semibold text-gray-900">Recent Tasks</h2>
          <Link to="/tasks" className="text-primary-600 hover:text-primary-500">
            View all →
          </Link>
        </div>
        
        <div className="space-y-3">
          {tasks.length === 0 ? (
            <p className="text-gray-500">No tasks yet. Create your first task!</p>
          ) : (
            tasks.map(task => (
              <div key={task.id} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                <div>
                  <h3 className="font-medium text-gray-900">{task.title}</h3>
                  <p className="text-sm text-gray-500">{task.status.replace('_', ' ')}</p>
                </div>
                <span className={`px-3 py-1 text-xs rounded-full ${
                  task.priority === 'high' ? 'bg-red-100 text-red-800' :
                  task.priority === 'medium' ? 'bg-yellow-100 text-yellow-800' :
                  'bg-green-100 text-green-800'
                }`}>
                  {task.priority}
                </span>
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  );
}
