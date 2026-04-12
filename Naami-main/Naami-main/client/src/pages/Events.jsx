import React, { useEffect, useMemo, useState } from 'react';
import { BranchHeader } from '../components/shared/BranchHeader';
import { Calendar, CheckCircle2, Clock3, MapPin } from 'lucide-react';
import { fetchMyRegistrations, hasAccessToken } from '../api/backend';

const FALLBACK_REGISTRATIONS = [
  {
    id: 'demo-reg-1',
    status: 'approved',
    registered_at: '2026-04-11T09:00:00Z',
    events: {
      title: 'Global AI Hackathon 2026',
      venue: 'IIT Bombay Main Hall',
      start_date: '2026-04-18T09:00:00Z',
      poster_url: 'https://images.unsplash.com/photo-1504384308090-c894fdcc538d?w=900&auto=format&fit=crop',
      is_paid: false,
      price: null,
    },
  },
  {
    id: 'demo-reg-2',
    status: 'pending',
    registered_at: '2026-04-09T15:20:00Z',
    events: {
      title: 'Startup Pitch Arena',
      venue: 'BITS Pilani Auditorium',
      start_date: '2026-04-27T11:00:00Z',
      poster_url: 'https://images.unsplash.com/photo-1540575467063-178a50c2df87?w=900&auto=format&fit=crop',
      is_paid: true,
      price: 499,
    },
  },
  {
    id: 'demo-reg-3',
    status: 'cancelled',
    registered_at: '2026-03-30T15:20:00Z',
    events: {
      title: 'Campus Design Sprint',
      venue: 'Online',
      start_date: '2026-04-02T12:00:00Z',
      poster_url: 'https://images.unsplash.com/photo-1531482615713-2afd69097998?w=900&auto=format&fit=crop',
      is_paid: false,
      price: null,
    },
  },
];

const formatDate = (value) => {
  if (!value) return 'Date TBA';
  const parsed = new Date(value);
  if (Number.isNaN(parsed.getTime())) return 'Date TBA';
  return parsed.toLocaleDateString(undefined, {
    month: 'short',
    day: 'numeric',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  });
};

const getStatusMeta = (status) => {
  const normalized = (status || '').toLowerCase();
  if (normalized === 'approved') {
    return {
      label: 'Confirmed',
      className: 'bg-emerald-50 text-emerald-700 border-emerald-200',
      icon: CheckCircle2,
    };
  }
  if (normalized === 'pending') {
    return {
      label: 'Pending',
      className: 'bg-amber-50 text-amber-700 border-amber-200',
      icon: Clock3,
    };
  }
  return {
    label: 'Cancelled',
    className: 'bg-slate-100 text-slate-600 border-slate-200',
    icon: Clock3,
  };
};

export const Events = () => {
  const [statusFilter, setStatusFilter] = useState('all');
  const [registrations, setRegistrations] = useState(FALLBACK_REGISTRATIONS);
  const [loading, setLoading] = useState(true);
  const [fallbackMode, setFallbackMode] = useState(false);
  const [warning, setWarning] = useState('');

  useEffect(() => {
    let alive = true;

    const load = async () => {
      setLoading(true);
      setWarning('');

      if (!hasAccessToken()) {
        if (!alive) return;
        setRegistrations(FALLBACK_REGISTRATIONS);
        setFallbackMode(true);
        setWarning('You are not signed in yet. Showing demo event registrations.');
        setLoading(false);
        return;
      }

      try {
        const data = await fetchMyRegistrations({ page: 1, limit: 50 });
        if (!alive) return;

        if (Array.isArray(data) && data.length > 0) {
          setRegistrations(data);
          setFallbackMode(false);
        } else {
          setRegistrations(FALLBACK_REGISTRATIONS);
          setFallbackMode(true);
          setWarning('No backend registrations found. Showing demo registrations.');
        }
      } catch (error) {
        if (!alive) return;
        setRegistrations(FALLBACK_REGISTRATIONS);
        setFallbackMode(true);
        setWarning(error.message || 'Could not load registrations from backend.');
      } finally {
        if (alive) setLoading(false);
      }
    };

    load();

    return () => {
      alive = false;
    };
  }, []);

  const filteredRegistrations = useMemo(() => {
    if (statusFilter === 'all') return registrations;
    return registrations.filter((item) => (item.status || '').toLowerCase() === statusFilter);
  }, [registrations, statusFilter]);

  const breadcrumbs = [
    { label: 'Naami College', path: '/' },
    { label: 'My Events', path: '/events' },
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
          <h1 className="text-xl font-black text-slate-900">My Registrations</h1>
          <div className="flex items-center gap-2 rounded-xl border border-slate-200 bg-white p-1">
            {['all', 'approved', 'pending', 'cancelled'].map((status) => {
              const active = statusFilter === status;
              return (
                <button
                  key={status}
                  type="button"
                  onClick={() => setStatusFilter(status)}
                  className={`rounded-lg px-3 py-1.5 text-xs font-bold uppercase transition-colors ${
                    active ? 'bg-violet-600 text-white' : 'text-slate-600 hover:bg-slate-100'
                  }`}
                >
                  {status}
                </button>
              );
            })}
          </div>
        </div>

        {loading ? (
          <div className="rounded-xl border border-slate-200 bg-white p-8 text-center text-sm text-slate-500">
            Loading your registrations...
          </div>
        ) : filteredRegistrations.length === 0 ? (
          <div className="rounded-xl border border-slate-200 bg-white p-8 text-center text-sm text-slate-500">
            No registrations found for this filter.
          </div>
        ) : (
          <div className="space-y-3">
            {filteredRegistrations.map((registration) => {
              const event = registration.events || {};
              const statusMeta = getStatusMeta(registration.status);
              const StatusIcon = statusMeta.icon;

              return (
                <article
                  key={registration.id}
                  className="rounded-xl border border-slate-200 bg-white shadow-sm overflow-hidden"
                >
                  <div className="md:flex">
                    <div className="md:w-52 h-36 md:h-auto bg-slate-100">
                      {event.poster_url || event.cover_image_url ? (
                        <img
                          src={event.poster_url || event.cover_image_url}
                          alt={event.title || 'Event'}
                          className="w-full h-full object-cover"
                        />
                      ) : null}
                    </div>

                    <div className="p-4 flex-1 space-y-2">
                      <div className="flex items-center justify-between gap-2">
                        <h2 className="text-[16px] font-bold text-slate-900">{event.title || 'Untitled Event'}</h2>
                        <span className={`inline-flex items-center gap-1 rounded-full border px-2.5 py-1 text-[11px] font-bold ${statusMeta.className}`}>
                          <StatusIcon className="w-3.5 h-3.5" />
                          {statusMeta.label}
                        </span>
                      </div>

                      <div className="flex items-center gap-2 text-[13px] text-slate-600">
                        <Calendar className="w-4 h-4" />
                        <span>{formatDate(event.start_date || event.start_at)}</span>
                      </div>

                      <div className="flex items-center gap-2 text-[13px] text-slate-600">
                        <MapPin className="w-4 h-4" />
                        <span>{event.venue || 'Venue TBA'}</span>
                      </div>

                      <p className="text-[12px] text-slate-500">
                        Registered on {formatDate(registration.registered_at)}
                      </p>

                      <p className="text-[12px] font-semibold text-slate-700">
                        {event.is_paid ? `Ticket: INR ${event.price ?? 0}` : 'Free registration'}
                      </p>
                    </div>
                  </div>
                </article>
              );
            })}
          </div>
        )}

        {fallbackMode && (
          <p className="text-xs text-slate-500">
            Backend connectivity is optional for this page: demo data remains available when API is not reachable.
          </p>
        )}
      </div>
    </div>
  );
};
