import React, { useEffect, useState } from "react";
import { Bell, CheckCheck } from "lucide-react";
import api from "../api/client";
import { NotificationItem } from "../types";
import { StatusBadge } from "../components/StatusBadge";

export const NotificationsPage: React.FC = () => {
  const [items, setItems] = useState<NotificationItem[]>([]);
  const [loading, setLoading] = useState(true);

  const loadNotifications = () => {
    setLoading(true);
    api
      .get("/custody/notifications/")
      .then((res) => setItems(res.data.results ?? res.data))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadNotifications();
  }, []);

  const markRead = async (id: number) => {
    await api.post(`/custody/notifications/${id}/read/`);
    loadNotifications();
  };

  const markAllRead = async () => {
    await api.post("/custody/notifications/mark-all-read/");
    loadNotifications();
  };

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-xl font-bold text-white">Forensic Alerts &amp; Notifications</h1>
          <p className="text-xs text-slate-400 mt-0.5">Integrity mismatch alerts and suspicious analysis notifications</p>
        </div>
        <button onClick={markAllRead} className="inline-flex items-center gap-1.5 px-3 py-2 bg-slate-800 hover:bg-slate-700 text-xs text-white rounded-lg">
          <CheckCheck className="h-4 w-4" /> Mark All Read
        </button>
      </div>

      <div className="space-y-3">
        {loading ? (
          <div className="text-xs text-slate-500 py-8 text-center">Loading notifications...</div>
        ) : items.length === 0 ? (
          <div className="bg-[#0D1322] border border-slate-800 rounded-xl p-8 text-center text-xs text-slate-500">
            No notifications yet.
          </div>
        ) : (
          items.map((n) => (
            <div
              key={n.id}
              className={`p-4 rounded-xl border text-xs flex items-start justify-between gap-4 ${
                n.is_read ? "bg-[#0D1322]/60 border-slate-800/70" : "bg-[#0D1322] border-blue-500/40"
              }`}
            >
              <div className="space-y-1">
                <div className="flex items-center gap-2">
                  <Bell className="h-4 w-4 text-blue-400" />
                  <span className="font-semibold text-white">{n.title}</span>
                  <StatusBadge status={n.severity} />
                </div>
                <p className="text-slate-300">{n.message}</p>
                <div className="text-[11px] text-slate-500">{new Date(n.created_at).toLocaleString()}</div>
              </div>
              {!n.is_read && (
                <button onClick={() => markRead(n.id)} className="px-2.5 py-1 bg-blue-600/20 text-blue-300 rounded hover:bg-blue-600/30 shrink-0">
                  Mark Read
                </button>
              )}
            </div>
          ))
        )}
      </div>
    </div>
  );
};
