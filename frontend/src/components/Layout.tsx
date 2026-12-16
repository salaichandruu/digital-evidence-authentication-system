import React, { useEffect, useState } from "react";
import { NavLink, Outlet, useLocation, useNavigate } from "react-router-dom";
import { motion } from "framer-motion";
import {
  Activity,
  Bell,
  Brain,
  ChevronRight,
  Cpu,
  FileSearch,
  FileText,
  FolderKanban,
  GitCompare,
  Hash,
  Image as ImageIcon,
  Layers,
  Link2,
  LogOut,
  Menu,
  PlusCircle,
  Settings,
  ShieldAlert,
  ShieldCheck,
  Upload,
  Users,
  Video,
  X,
} from "lucide-react";
import api from "../api/client";
import { useAuth } from "../context/AuthContext";

export const Layout: React.FC = () => {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [unreadCount, setUnreadCount] = useState(0);

  useEffect(() => {
    api
      .get("/custody/notifications/?is_read=false")
      .then((res) => {
        const count = res.data.count ?? (Array.isArray(res.data) ? res.data.length : 0);
        setUnreadCount(count);
      })
      .catch(() => {});
  }, [location.pathname]);

  const handleLogout = async () => {
    await logout();
    navigate("/login");
  };

  const isAdmin = user?.role === "ADMIN";

  const navSections = [
    {
      title: "Overview",
      items: [
        ...(isAdmin
          ? [{ to: "/admin-dashboard", label: "Admin Dashboard", icon: ShieldAlert }]
          : []),
        { to: "/dashboard", label: "Investigator Dashboard", icon: Activity },
        ...(isAdmin ? [{ to: "/users", label: "User Management", icon: Users }] : []),
      ],
    },
    {
      title: "Case & Evidence",
      items: [
        { to: "/investigations", label: "Investigations", icon: FolderKanban },
        { to: "/investigations/new", label: "Create Investigation", icon: PlusCircle },
        { to: "/evidence/upload", label: "Evidence Upload", icon: Upload },
        { to: "/evidence", label: "Evidence Repository", icon: Layers },
        { to: "/integrity", label: "SHA-256 Verification", icon: ShieldCheck },
      ],
    },
    {
      title: "Forensic Lab",
      items: [
        { to: "/forensics/image", label: "Image Forensic Analysis", icon: ImageIcon },
        { to: "/forensics/ela", label: "ELA Visualization", icon: Cpu },
        { to: "/forensics/cnn", label: "CNN Analysis", icon: Brain },
        { to: "/forensics/phash", label: "pHash Comparison", icon: Hash },
        { to: "/forensics/video", label: "Video Forensics", icon: Video },
        { to: "/forensics/metadata", label: "Metadata & Isolation Forest", icon: FileSearch },
        { to: "/forensics/compare", label: "Evidence Comparison", icon: GitCompare },
      ],
    },
    {
      title: "Compliance & Output",
      items: [
        { to: "/custody", label: "Chain of Custody", icon: Link2 },
        { to: "/reports", label: "Forensic Reports (PDF)", icon: FileText },
        { to: "/notifications", label: "Notifications", icon: Bell, badge: unreadCount },
        { to: "/profile", label: "Profile & Settings", icon: Settings },
      ],
    },
  ];

  return (
    <div className="min-h-screen bg-[#070B14] text-slate-100 flex">
      {/* Mobile overlay */}
      {sidebarOpen && (
        <div
          className="fixed inset-0 bg-black/60 z-30 lg:hidden"
          onClick={() => setSidebarOpen(false)}
        />
      )}

      {/* Sidebar */}
      <aside
        className={`fixed lg:static inset-y-0 left-0 z-40 w-64 bg-[#0D1322] border-r border-slate-800/80 flex flex-col transition-transform duration-200 ${
          sidebarOpen ? "translate-x-0" : "-translate-x-full lg:translate-x-0"
        }`}
      >
        <div className="h-16 px-4 flex items-center justify-between border-b border-slate-800/80">
          <div className="flex items-center gap-2.5">
            <div className="h-9 w-9 rounded-lg bg-blue-600/20 border border-blue-500/40 flex items-center justify-center">
              <ShieldCheck className="h-5 w-5 text-blue-400" />
            </div>
            <div>
              <div className="text-sm font-bold tracking-wide text-white">CYBERFORENSICS</div>
              <div className="text-[10px] text-cyan-400 uppercase tracking-wider">SHA-256 & CNN Lab</div>
            </div>
          </div>
          <button onClick={() => setSidebarOpen(false)} className="lg:hidden text-slate-400 hover:text-white">
            <X className="h-5 w-5" />
          </button>
        </div>

        <nav className="flex-1 overflow-y-auto px-3 py-4 space-y-5">
          {navSections.map((sec) => (
            <div key={sec.title}>
              <div className="px-3 mb-1.5 text-[11px] font-semibold uppercase tracking-wider text-slate-500">
                {sec.title}
              </div>
              <div className="space-y-0.5">
                {sec.items.map((item) => {
                  const Icon = item.icon;
                  return (
                    <NavLink
                      key={item.to}
                      to={item.to}
                      end={item.to === "/investigations" || item.to === "/evidence"}
                      onClick={() => setSidebarOpen(false)}
                      className={({ isActive }) =>
                        `flex items-center justify-between px-3 py-2 rounded-lg text-xs font-medium transition-colors ${
                          isActive
                            ? "bg-blue-600/20 text-blue-300 border border-blue-500/30"
                            : "text-slate-400 hover:text-slate-100 hover:bg-slate-800/60"
                        }`
                      }
                    >
                      <span className="flex items-center gap-2.5 truncate">
                        <Icon className="h-4 w-4 shrink-0" />
                        <span className="truncate">{item.label}</span>
                      </span>
                      {item.badge && item.badge > 0 ? (
                        <span className="ml-2 px-1.5 py-0.5 text-[10px] rounded-full bg-rose-500 text-white font-semibold">
                          {item.badge}
                        </span>
                      ) : (
                        <ChevronRight className="h-3 w-3 opacity-30" />
                      )}
                    </NavLink>
                  );
                })}
              </div>
            </div>
          ))}
        </nav>

        <div className="p-3 border-t border-slate-800/80 bg-[#0A0F1C]">
          <div className="flex items-center justify-between">
            <div className="min-w-0">
              <p className="text-xs font-semibold text-white truncate">{user?.full_name || user?.username}</p>
              <p className="text-[11px] text-blue-400 font-mono">{user?.role}</p>
            </div>
            <button
              onClick={handleLogout}
              title="Sign Out"
              className="p-2 rounded-lg text-slate-400 hover:text-rose-400 hover:bg-rose-500/10 transition-colors"
            >
              <LogOut className="h-4 w-4" />
            </button>
          </div>
        </div>
      </aside>

      {/* Main Content */}
      <div className="flex-1 flex flex-col min-w-0">
        <header className="h-16 bg-[#0D1322]/90 backdrop-blur border-b border-slate-800/80 px-4 lg:px-6 flex items-center justify-between sticky top-0 z-20">
          <div className="flex items-center gap-3">
            <button
              onClick={() => setSidebarOpen(true)}
              className="lg:hidden p-2 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800"
            >
              <Menu className="h-5 w-5" />
            </button>
            <div className="hidden sm:block text-xs text-slate-400">
              Digital Evidence Authentication &amp; Tampering Detection Platform
            </div>
          </div>

          <div className="flex items-center gap-3">
            <NavLink
              to="/notifications"
              className="relative p-2 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800 transition-colors"
            >
              <Bell className="h-4 w-4" />
              {unreadCount > 0 && (
                <span className="absolute top-1 right-1 h-2 w-2 rounded-full bg-rose-500" />
              )}
            </NavLink>
            <NavLink
              to="/profile"
              className="px-3 py-1.5 rounded-lg bg-slate-800/80 border border-slate-700 text-xs text-slate-200 hover:border-blue-500/40"
            >
              {user?.username} ({user?.role})
            </NavLink>
          </div>
        </header>

        <main className="flex-1 p-4 lg:p-6 overflow-x-hidden">
          <motion.div
            key={location.pathname}
            initial={{ opacity: 0, y: 6 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.2 }}
          >
            <Outlet />
          </motion.div>
        </main>
      </div>
    </div>
  );
};
