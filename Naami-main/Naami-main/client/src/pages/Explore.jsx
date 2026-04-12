import React, { useEffect, useMemo, useState } from 'react';
import { BranchHeader } from '../components/shared/BranchHeader';
import { Calendar, MapPin, Search, Sparkles } from 'lucide-react';
import {
  fetchExploreCategories,
  fetchExploreFeatured,
  fetchExploreGrid,
} from '../api/backend';

const FALLBACK_FEATURED = [
  {
    id: 'demo-featured-1',
    title: 'Campus Hack Sprint',
    category: 'Hackathon',
    college_name: 'IIT Bombay',
    city: 'Mumbai',
    start_at: '2026-04-18T09:00:00Z',
    cover_image_url: 'https://images.unsplash.com/photo-1504384308090-c894fdcc538d?w=1200&auto=format&fit=crop',
  },
  {
    id: 'demo-featured-2',
    title: 'Naami Culture Night',
    category: 'Cultural',
    college_name: 'IIT Delhi',
    city: 'Delhi',
    start_at: '2026-04-22T18:00:00Z',
    cover_image_url: 'https://images.unsplash.com/photo-1492684223066-81342ee5ff30?w=1200&auto=format&fit=crop',
  },
];

const FALLBACK_CATEGORIES = [
  { id: 'all', name: 'All', event_count: 0 },
  { id: 'hackathon', name: 'Hackathon', event_count: 0 },
  { id: 'workshop', name: 'Workshop', event_count: 0 },
  { id: 'cultural', name: 'Cultural', event_count: 0 },
];

const FALLBACK_EVENTS = [
  {
    id: 'demo-event-1',
    title: 'AI Product Buildathon',
    category: 'Hackathon',
    college_name: 'BITS Pilani',
    city: 'Pilani',
    start_at: '2026-04-28T10:00:00Z',
    cover_image_url: 'https://images.unsplash.com/photo-1531482615713-2afd69097998?w=900&auto=format&fit=crop',
    is_paid: false,
  },
  {
    id: 'demo-event-2',
    title: 'UI Systems Lab',
    category: 'Workshop',
    college_name: 'IIIT Delhi',
    city: 'Delhi',
    start_at: '2026-05-01T11:00:00Z',
    cover_image_url: 'https://images.unsplash.com/photo-1511578314322-379afb476865?w=900&auto=format&fit=crop',
    is_paid: true,
    price: 299,
  },
  {
    id: 'demo-event-3',
    title: 'Open Mic Campus Sessions',
    category: 'Cultural',
    college_name: 'NIT Trichy',
    city: 'Trichy',
    start_at: '2026-05-04T17:30:00Z',
    cover_image_url: 'https://images.unsplash.com/photo-1540575467063-178a50c2df87?w=900&auto=format&fit=crop',
    is_paid: false,
  },
];

const formatEventDate = (value) => {
  if (!value) return 'Date TBA';
  const parsed = new Date(value);
  if (Number.isNaN(parsed.getTime())) return 'Date TBA';
  return parsed.toLocaleDateString(undefined, {
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  });
};

export const Explore = () => {
  const [search, setSearch] = useState('');
  const [activeCategory, setActiveCategory] = useState('All');
  const [featured, setFeatured] = useState(FALLBACK_FEATURED);
  const [categories, setCategories] = useState(FALLBACK_CATEGORIES);
  const [events, setEvents] = useState(FALLBACK_EVENTS);
  const [loadingEvents, setLoadingEvents] = useState(true);
  const [fallbackMode, setFallbackMode] = useState(false);

  useEffect(() => {
    let alive = true;

    const loadMeta = async () => {
      try {
        const [featuredData, categoriesData] = await Promise.all([
          fetchExploreFeatured(6),
          fetchExploreCategories(),
        ]);

        if (!alive) return;

        if (Array.isArray(featuredData) && featuredData.length > 0) {
          setFeatured(featuredData);
        }

        if (Array.isArray(categoriesData) && categoriesData.length > 0) {
          setCategories([{ id: 'all', name: 'All', event_count: 0 }, ...categoriesData]);
        }
      } catch {
        if (!alive) return;
        setFallbackMode(true);
      }
    };

    loadMeta();

    return () => {
      alive = false;
    };
  }, []);

  useEffect(() => {
    let alive = true;

    const loadGrid = async () => {
      setLoadingEvents(true);
      try {
        const data = await fetchExploreGrid({
          page: 1,
          limit: 12,
          category: activeCategory === 'All' ? undefined : activeCategory,
          search,
        });

        if (!alive) return;

        if (Array.isArray(data) && data.length > 0) {
          setEvents(data);
          setFallbackMode(false);
        } else {
          setEvents(FALLBACK_EVENTS);
          setFallbackMode(true);
        }
      } catch {
        if (!alive) return;
        setEvents(FALLBACK_EVENTS);
        setFallbackMode(true);
      } finally {
        if (alive) setLoadingEvents(false);
      }
    };

    loadGrid();

    return () => {
      alive = false;
    };
  }, [activeCategory, search]);

  const filteredEvents = useMemo(() => {
    const s = search.trim().toLowerCase();
    if (!s) return events;
    return events.filter((event) => {
      const haystack = [
        event.title,
        event.category,
        event.college_name,
        event.city,
      ]
        .filter(Boolean)
        .join(' ')
        .toLowerCase();
      return haystack.includes(s);
    });
  }, [events, search]);

  const breadcrumbs = [
    { label: 'Naami College', path: '/' },
    { label: 'Explore', path: '/explore' },
  ];

  return (
    <div className="flex flex-col min-h-screen bg-[#FAFAFF]">
      <BranchHeader breadcrumbs={breadcrumbs} />

      <div className="p-4 md:p-6 space-y-5">
        {fallbackMode && (
          <div className="rounded-xl border border-amber-200 bg-amber-50 px-4 py-3 text-[13px] text-amber-800">
            Showing fallback explore data because backend data is currently unavailable.
          </div>
        )}

        <div className="relative">
          <Search className="w-4 h-4 absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" />
          <input
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search events, colleges, categories"
            className="w-full rounded-xl border border-slate-200 bg-white pl-10 pr-3 py-2.5 text-sm outline-none focus:border-violet-400"
          />
        </div>

        <section className="rounded-2xl border border-violet-100 bg-white p-4 shadow-sm">
          <h2 className="text-sm font-black tracking-wide text-slate-900 flex items-center gap-2 mb-3">
            <Sparkles className="w-4 h-4 text-violet-600" /> Featured
          </h2>
          <div className="grid gap-3 md:grid-cols-2">
            {featured.slice(0, 2).map((event) => (
              <article key={event.id} className="rounded-xl overflow-hidden border border-slate-100 bg-slate-50">
                <div className="h-36 bg-slate-200">
                  {event.cover_image_url ? (
                    <img src={event.cover_image_url} alt={event.title} className="w-full h-full object-cover" />
                  ) : null}
                </div>
                <div className="p-3">
                  <p className="text-[11px] font-bold uppercase tracking-wide text-violet-600">{event.category || 'Event'}</p>
                  <h3 className="text-[15px] font-bold text-slate-900 mt-1">{event.title}</h3>
                  <p className="text-xs text-slate-500 mt-1">{event.college_name || 'Naami'}{event.city ? `, ${event.city}` : ''}</p>
                  <p className="text-xs text-slate-500 mt-1">{formatEventDate(event.start_at)}</p>
                </div>
              </article>
            ))}
          </div>
        </section>

        <section className="space-y-3">
          <div className="flex gap-2 overflow-x-auto pb-1">
            {categories.map((category) => {
              const name = category.name || 'All';
              const isActive = activeCategory === name;
              return (
                <button
                  key={category.id || name}
                  type="button"
                  onClick={() => setActiveCategory(name)}
                  className={`whitespace-nowrap rounded-full px-3 py-1.5 text-xs font-bold border transition-colors ${
                    isActive
                      ? 'bg-violet-600 text-white border-violet-600'
                      : 'bg-white text-slate-600 border-slate-200 hover:bg-slate-50'
                  }`}
                >
                  {name}
                  {typeof category.event_count === 'number' && category.event_count > 0 ? ` (${category.event_count})` : ''}
                </button>
              );
            })}
          </div>

          <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-3">
            {loadingEvents ? (
              <div className="col-span-full rounded-xl border border-slate-200 bg-white p-6 text-center text-sm text-slate-500">
                Loading events...
              </div>
            ) : filteredEvents.length === 0 ? (
              <div className="col-span-full rounded-xl border border-slate-200 bg-white p-6 text-center text-sm text-slate-500">
                No events match your search right now.
              </div>
            ) : (
              filteredEvents.map((event) => (
                <article key={event.id} className="rounded-xl overflow-hidden border border-slate-200 bg-white shadow-sm">
                  <div className="h-32 bg-slate-100">
                    {event.cover_image_url ? (
                      <img src={event.cover_image_url} alt={event.title} className="w-full h-full object-cover" />
                    ) : null}
                  </div>
                  <div className="p-3 space-y-2">
                    <p className="text-[11px] font-bold uppercase tracking-wide text-violet-600">{event.category || 'Event'}</p>
                    <h3 className="text-[14px] font-bold text-slate-900 leading-snug">{event.title}</h3>

                    <div className="flex items-center gap-2 text-[12px] text-slate-500">
                      <Calendar className="w-3.5 h-3.5" />
                      <span>{formatEventDate(event.start_at)}</span>
                    </div>

                    <div className="flex items-center gap-2 text-[12px] text-slate-500">
                      <MapPin className="w-3.5 h-3.5" />
                      <span>{event.college_name || 'Naami'}{event.city ? `, ${event.city}` : ''}</span>
                    </div>

                    <p className="text-xs font-semibold text-slate-700">
                      {event.is_paid ? `Entry fee: INR ${event.price ?? 0}` : 'Free entry'}
                    </p>
                  </div>
                </article>
              ))
            )}
          </div>
        </section>
      </div>
    </div>
  );
};
