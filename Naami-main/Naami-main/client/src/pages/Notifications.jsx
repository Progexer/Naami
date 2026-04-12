import React, { useEffect, useMemo, useState } from 'react';
import { BranchHeader } from '../components/shared/BranchHeader';
import { Bell, CheckCheck } from 'lucide-react';
import {
  fetchNotifications,
  hasAccessToken,
  markAllNotificationsRead,
  markNotificationRead,
} from '../api/backend';

const FALLBACK_NOTIFICATIONS = [
  {
    id: 'demo-notif-1',
    title: 'Registration approved',
    body: 'Your registration for Global AI Hackathon 2026 has been approved.',
    type: 'registration_update',
    is_read: false,
    created_at: '2026-04-11T08:30:00Z',
  },
  {
    id: 'demo-notif-2',
    title: 'Event reminder',
    body: 'Startup Pitch Arena starts in 24 hours. Keep your QR pass ready.',
    type: 'event_reminder',
    is_read: false,
    created_at: '2026-04-10T10:30:00Z',
  },
  {
    id: 'demo-notif-3',
    title: 'Payment successful',
    body: 'Payment confirmed for UI Systems Lab. Your ticket is active.',
    type: 'payment_success',
    is_read: true,
    created_at: '2026-04-09T14:30:00Z',
  },
];

const formatTime = (value) => {
  if (!value) return 'Just now';
  const parsed = new Date(value);
  if (Number.isNaN(parsed.getTime())) return 'Just now';
  return parsed.toLocaleString(undefined, {
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  });
};

const labelFromType = (type) => {
  const map = {
    registration_update: 'Events',
    event_reminder: 'Reminders',
    payment_success: 'Payments',
  };
  return map[type] || 'General';
};

export const Notifications = () => {
  const [notifications, setNotifications] = useState(FALLBACK_NOTIFICATIONS);
  const [activeFilter, setActiveFilter] = useState('all');
  const [loading, setLoading] = useState(true);
  const [warning, setWarning] = useState('');
  const [fallbackMode, setFallbackMode] = useState(false);

  useEffect(() => {
    let alive = true;

    const load = async () => {
      setLoading(true);
      setWarning('');

      if (!hasAccessToken()) {
        if (!alive) return;
        setFallbackMode(true);
        setNotifications(FALLBACK_NOTIFICATIONS);
        setWarning('You are not signed in yet. Showing demo notifications.');
        setLoading(false);
        return;
      }

      try {
        const data = await fetchNotifications();
        if (!alive) return;

        if (Array.isArray(data) && data.length > 0) {
          setNotifications(data);
          setFallbackMode(false);
        } else {
          setNotifications(FALLBACK_NOTIFICATIONS);
          setFallbackMode(true);
          setWarning('No backend notifications found. Showing demo notifications.');
        }
      } catch (error) {
        if (!alive) return;
        setFallbackMode(true);
        setNotifications(FALLBACK_NOTIFICATIONS);
        setWarning(error.message || 'Could not load notifications from backend.');
      } finally {
        if (alive) setLoading(false);
      }
    };

    load();

    return () => {
      alive = false;
    };
  }, []);

  const filteredNotifications = useMemo(() => {
    if (activeFilter === 'all') return notifications;
    if (activeFilter === 'unread') return notifications.filter((item) => !item.is_read);
    return notifications.filter((item) => labelFromType(item.type).toLowerCase() === activeFilter);
  }, [activeFilter, notifications]);

  const handleMarkRead = async (item) => {
    if (item.is_read) return;

    setNotifications((current) =>
      current.map((notification) =>
        notification.id === item.id ? { ...notification, is_read: true } : notification,
      ),
    );

    if (fallbackMode) return;

    try {
      await markNotificationRead(item.id);
    } catch {
      // Keep optimistic state in UI.
    }
  };

  const handleMarkAll = async () => {
    setNotifications((current) => current.map((item) => ({ ...item, is_read: true })));
    if (fallbackMode) return;
    try {
      await markAllNotificationsRead();
    } catch {
      // Keep optimistic state in UI.
    }
  };

  const breadcrumbs = [
    { label: 'Naami College', path: '/' },
    { label: 'Notifications', path: '/notifications' },
  ];

  return (
    <div className="flex flex-col min-h-screen bg-[#FAFAFF]">
      <BranchHeader breadcrumbs={breadcrumbs} />

      <div className="p-4 md:p-6 space-y-4">
        {warning && (
          <div className="rounded-xl border border-amber-200 bg-amber-50 px-4 py-3 text-[13px] text-amber-800">
            {warning}
          </div>
        )}

        <div className="flex items-center justify-between gap-3">
          <h1 className="text-xl font-black text-slate-900 flex items-center gap-2">
            <Bell className="w-5 h-5 text-violet-600" /> Notifications
          </h1>
          <button
            type="button"
            onClick={handleMarkAll}
            className="inline-flex items-center gap-1 rounded-lg border border-slate-200 bg-white px-3 py-1.5 text-xs font-bold text-slate-600 hover:bg-slate-50"
          >
            <CheckCheck className="w-3.5 h-3.5" /> Mark all read
          </button>
        </div>

        <div className="flex gap-2">
          {[
            { key: 'all', label: 'All' },
            { key: 'unread', label: 'Unread' },
            { key: 'events', label: 'Events' },
            { key: 'payments', label: 'Payments' },
            { key: 'reminders', label: 'Reminders' },
          ].map((filter) => {
            const active = activeFilter === filter.key;
            return (
              <button
                key={filter.key}
                type="button"
                onClick={() => setActiveFilter(filter.key)}
                className={`rounded-full px-3 py-1.5 text-xs font-bold border transition-colors ${
                  active
                    ? 'bg-violet-600 text-white border-violet-600'
                    : 'bg-white text-slate-600 border-slate-200 hover:bg-slate-50'
                }`}
              >
                {filter.label}
              </button>
            );
          })}
        </div>

        {loading ? (
          <div className="rounded-xl border border-slate-200 bg-white p-8 text-center text-sm text-slate-500">
            Loading notifications...
          </div>
        ) : filteredNotifications.length === 0 ? (
          <div className="rounded-xl border border-slate-200 bg-white p-8 text-center text-sm text-slate-500">
            No notifications found for this filter.
          </div>
        ) : (
          <div className="space-y-2">
            {filteredNotifications.map((item) => (
              <button
                key={item.id}
                type="button"
                onClick={() => handleMarkRead(item)}
                className={`w-full rounded-xl border px-4 py-3 text-left transition-colors ${
                  item.is_read
                    ? 'bg-white border-slate-200 hover:bg-slate-50'
                    : 'bg-violet-50 border-violet-200 hover:bg-violet-100'
                }`}
              >
                <div className="flex items-start justify-between gap-3">
                  <div>
                    <p className="text-[11px] font-bold uppercase tracking-wide text-violet-700">
                      {labelFromType(item.type)}
                    </p>
                    <p className="text-[14px] font-bold text-slate-900 mt-0.5">{item.title || 'Notification'}</p>
                    <p className="text-[13px] text-slate-600 mt-1 leading-relaxed">{item.body || item.text || 'No details'}</p>
                    <p className="text-[12px] text-slate-500 mt-2">{formatTime(item.created_at)}</p>
                  </div>
                  {!item.is_read && <span className="mt-1 w-2.5 h-2.5 rounded-full bg-violet-600" />}
                </div>
              </button>
            ))}
          </div>
        )}

        {fallbackMode && (
          <p className="text-xs text-slate-500">
            Backend connectivity is optional for this page: demo notifications remain available when API is unreachable.
          </p>
        )}
      </div>
    </div>
  );
};
