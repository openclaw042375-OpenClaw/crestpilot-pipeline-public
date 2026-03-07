import { LayoutDashboard, Bot, Kanban, Film, CalendarDays, Brain, MessageSquare, Puzzle, Wrench, Settings, Plus } from 'lucide-react';
import { NavLink } from 'react-router-dom';

const navItems = [
  { path: '/', icon: LayoutDashboard, label: 'Overview' },
  { path: '/agents', icon: Bot, label: 'Agents' },
  { path: '/board', icon: Kanban, label: 'Board' },
  { path: '/content', icon: Film, label: 'Content' },
  { path: '/calendar', icon: CalendarDays, label: 'Calendar' },
  { path: '/memory', icon: Brain, label: 'Memory' },
  { path: '/chat', icon: MessageSquare, label: 'Chat' },
  { path: '/skills', icon: Puzzle, label: 'Skills' },
  { path: '/tools', icon: Wrench, label: 'Tools' },
  { path: '/settings', icon: Settings, label: 'Settings' },
];

export default function Sidebar({ isOpen, onToggle }) {
  return (
    &lt;&gt;
      {/* Mobile overlay */}
      {isOpen &amp;&amp; (
        &lt;div className="fixed inset-0 z-40 bg-black/50 md:hidden" onClick={onToggle} /&gt;
      )}
      {/* Sidebar */}
      &lt;aside className={`fixed left-0 top-[60px] h-[calc(100vh-60px)] z-50 transition-all duration-200 bg-zs-sidebar border-r border-zs-border md:translate-x-0 ${
        isOpen ? 'translate-x-0 w-64' : '-translate-x-full w-64 md:w-16'
      } overflow-y-auto flex flex-col`}&gt;
        {/* Logo */}
        &lt;div className="p-4 border-b border-zs-border flex items-center space-x-3"&gt;
          &lt;div className="w-8 h-8 bg-gradient-to-r from-zs-cyan to-blue-500 rounded flex items-center justify-center"&gt;
            &lt;span className="font-heading text-xs font-bold text-black"&gt;ZS&lt;/span&gt;
          &lt;/div&gt;
          &lt;span className={`font-heading text-lg transition-all ${isOpen ? 'block' : 'hidden md:block'}`}&gt;ZERO SIGNAL&lt;/span&gt;
        &lt;/div&gt;
        {/* Nav */}
        &lt;nav className="flex-1 p-2"&gt;
          {navItems.map(({ path, icon: Icon, label }) =&gt; (
            &lt;NavLink
              key={path}
              to={path}
              className={({ isActive }) =&gt;
                `flex items-center space-x-3 p-3 rounded-lg transition-all group relative ${
                  isActive
                    ? 'bg-zs-card border-l-4 border-zs-cyan text-zs-cyan shadow-lg'
                    : 'text-zs-textMuted hover:text-zs-text hover:bg-zs-card/50'
                } ${isOpen ? '' : 'justify-center md:justify-start'}`
              }
            &gt;
              {({ isActive }) =&gt; (
                &lt;&gt;
                  &lt;Icon className="w-5 h-5 flex-shrink-0" /&gt;
                  &lt;span className={`${isOpen ? 'block' : 'hidden md:block'} whitespace-nowrap`}&gt;{label}&lt;/span&gt;
                &lt;/&gt;
              )}
            &lt;/NavLink&gt;
          ))}
        &lt;/nav&gt;
        {/* Bottom button */}
        &lt;div className="p-4 border-t border-zs-border mt-auto"&gt;
          &lt;button className="w-full flex items-center justify-center space-x-3 bg-zs-cyan/20 hover:bg-zs-cyan/30 text-zs-cyan border border-zs-cyan/30 p-3 rounded-lg transition-all group"&gt;
            &lt;Plus className="w-5 h-5" /&gt;
            &lt;span className={`${isOpen ? 'block' : 'hidden md:block'}`}&gt;+ Upload Skill&lt;/span&gt;
          &lt;/button&gt;
        &lt;/div&gt;
      &lt;/aside&gt;
      {/* Mobile toggle button */}
      &lt;button
        className="fixed top-16 left-4 z-60 md:hidden p-2 bg-zs-sidebar border border-zs-border rounded-lg"
        onClick={onToggle}
      &gt;
        &lt;svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"&gt;
          &lt;path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 6h16M4 12h16M4 18h16" /&gt;
        &lt;/svg&gt;
      &lt;/button&gt;
    &lt;/&gt;
  );
}