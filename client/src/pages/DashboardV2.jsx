import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence, useTransform, useMotionValue, animate } from 'framer-motion';
import { 
  Home, Search, Play, LayoutGrid, Calendar, Trophy, 
  Bell, User, Heart, MessageCircle, Share2, Bookmark,
  TrendingUp, Users, MoreHorizontal, ChevronRight,
  Sparkles, MapPin, Clock, ArrowDown, ArrowUp, SlidersHorizontal,
  Zap, ArrowLeft, ArrowRight, X
} from 'lucide-react';

/* ────────────────────────────────────────────────────────
   DESIGN SYSTEM & THEME
   ──────────────────────────────────────────────────────── */

// eslint-disable-next-line no-unused-vars
const COLORS = {
  background: '#FFFFFF',
  surface: '#F8FAFC',
  primary: '#7C3AED',   // Violet-600
  secondary: '#E8DFF5', // Light Lavender
  accent: '#7C3AED',    // Clean violet for highlights
  text: {
    main: '#0F172A',
    muted: '#64748B',
  }
};

const BENTO = "bg-white border border-slate-100 shadow-[0_2px_12px_rgba(0,0,0,0.04)]";

const SPRING = { stiffness: 260, damping: 20 };

/* ────────────────────────────────────────────────────────
   MOCK DATA
   ──────────────────────────────────────────────────────── */

const MOCK_DATA = {
  user: {
    name: "Ritesh Sharma",
    college: "IIT Bombay",
    handle: "@ritesh_naami",
    avatar: "https://api.dicebear.com/7.x/avataaars/svg?seed=Ritesh",
    tags: ["Designer", "FullStack"],
    stats: { connections: 482, points: 1250, rank: 42 },
    upcoming: [
      { id: 1, title: "Eureka! Startup Summit", time: "2h 45m" },
      { id: 2, title: "Smart India Hackathon", time: "5d 12h" }
    ]
  },
  navItems: [
    { id: 'feed', icon: Home, label: 'Home' },
    { id: 'explore', icon: Search, label: 'Explore' },
    { id: 'reels', icon: Play, label: 'Discover' },
    { id: 'categories', icon: LayoutGrid, label: 'Categories' },
    { id: 'my-events', icon: Calendar, label: 'My Events' },
    { id: 'notifications', icon: Bell, label: 'Notifications' },
    { id: 'profile', icon: User, label: 'Profile' },
  ],
  liveMoments: [
    { id: 1, organizer: "E-Cell IITB", avatar: "https://api.dicebear.com/7.x/avataaars/svg?seed=ecell" },
    { id: 2, organizer: "Mood Indigo", avatar: "https://api.dicebear.com/7.x/avataaars/svg?seed=moodi" },
    { id: 3, organizer: "TechFest", avatar: "https://api.dicebear.com/7.x/avataaars/svg?seed=techfest" },
    { id: 4, organizer: "DesignSoc", avatar: "https://api.dicebear.com/7.x/avataaars/svg?seed=design" },
    { id: 5, organizer: "IITB Racing", avatar: "https://api.dicebear.com/7.x/avataaars/svg?seed=racing" },
  ],
  events: [
    {
      id: 1,
      category: 'Hackathon',
      title: 'Global AI Hackathon 2026',
      organizer: 'Tech Club',
      college: 'IIT Bombay',
      date: 'Apr 18',
      prize: '₹50,000',
      image: 'https://images.unsplash.com/photo-1550751827-4bd374c3f58b?auto=format&fit=crop&q=80&w=800',
      description: 'The biggest AI hackathon of the year. Build the future with Generative AI.',
      tags: ['AI', 'Python', 'ML'],
      timestamp: '2h ago',
      likes: 1240,
      comments: 86
    },
    {
      id: 2,
      category: 'Cultural',
      title: 'Spring Symphony: Music Night',
      organizer: 'Cultural Soc',
      college: 'IIT Delhi',
      date: 'Apr 20',
      prize: 'N/A',
      image: 'https://images.unsplash.com/photo-1514525253361-b83f859b73c0?auto=format&fit=crop&q=80&w=800',
      description: 'An evening of classical and contemporary fusion music featuring the college choir.',
      tags: ['Music', 'Night', 'Performance'],
      timestamp: '5h ago',
      likes: 850,
      comments: 42
    },
    {
      id: 3,
      category: 'Workshop',
      title: 'Full Stack Web Dev Masterclass',
      organizer: 'DevClub',
      college: 'BITS Pilani',
      date: 'Apr 22',
      prize: 'Certificate',
      image: 'https://images.unsplash.com/photo-1587620962725-abab7fe55159?auto=format&fit=crop&q=80&w=800',
      description: 'Intensive 2-day workshop on React, Node.js, and MongoDB.',
      tags: ['React', 'Web', 'Dev'],
      timestamp: '1d ago',
      likes: 2100,
      comments: 110
    }
  ],
  leaderboard: [
    { rank: 1, name: "Advait Rao", score: 8540, delta: 120 },
    { rank: 2, name: "Mehak Jain", score: 8210, delta: -45 },
    { rank: 3, name: "Samkit Shah", score: 7980, delta: 230 }
  ],
  hotThisWeek: [
    { title: "Eureka! Startup Summit", info: "IIT Bombay · 💰 ₹1L" },
    { title: "Smart India Hackathon", info: "National · 💰 ₹2L" }
  ]
};

const CATEGORY_COLORS = {
  Hackathon: "border-l-[#7C3AED]",
  Cultural: "border-l-[#F97316]",
  Workshop: "border-l-[#14B8A6]",
  "Annual Fest": "border-l-[#EC4899]",
  "Project Showcase": "border-l-[#3B82F6]",
  Competition: "border-l-[#EAB308]",
};

/* ────────────────────────────────────────────────────────
   SUB-COMPONENTS: ATOMS & UTILS
   ──────────────────────────────────────────────────────── */

const BentoCard = ({ children, className = "", hover = false, onClick }) => (
  <motion.div
    onClick={onClick}
    whileHover={hover ? { y: -4, boxShadow: "0 12px 24px rgba(0,0,0,0.08)" } : {}}
    className={`${BENTO} rounded-2xl overflow-hidden ${className}`}
  >
    {children}
  </motion.div>
);

const RippleButton = ({ children, className = "", onClick, variant = "primary" }) => {
  const bg = variant === "primary" ? "bg-gray-900 text-white" : "bg-[#E8DFF5] text-[#7C3AED] border border-[#7C3AED]/10";
  return (
    <motion.button
      whileTap={{ scale: 0.95 }}
      whileHover={{ scale: 1.02 }}
      className={`relative overflow-hidden font-bold tracking-tight rounded-xl transition-all ${bg} ${className}`}
      onClick={onClick}
    >
      {children}
    </motion.button>
  );
};

const NavItem = ({ item, active, onClick }) => (
  <motion.button
    onClick={() => onClick(item.id)}
    whileHover={{ x: 6 }}
    className={`w-full flex items-center gap-[10px] px-[12px] py-[10px] rounded-[10px] transition-all relative group ${
      active ? 'bg-[#7C3AED]' : 'hover:bg-[#F3F0FF]'
    }`}
  >
    <item.icon className={`w-[20px] h-[20px] relative z-10 transition-colors ${
      active ? 'text-white' : 'text-slate-500 group-hover:text-[#7C3AED]'
    }`} />
    <span className={`text-[14px] font-bold relative z-10 tracking-tight transition-colors ${
      active ? 'text-white' : 'text-slate-500 group-hover:text-[#7C3AED]'
    }`}>
      {item.label}
    </span>
  </motion.button>
);

const ParticleBackground = () => {
  return (
    <div className="fixed inset-0 pointer-events-none z-0 overflow-hidden bg-white">
      {/* Light Grid Pattern */}
      <div 
        className="absolute inset-0 opacity-[0.03]"
        style={{ backgroundImage: 'radial-gradient(#000 1px, transparent 1px)', backgroundSize: '32px 32px' }}
      />
      {/* Subtle colorful blobs (very faint) */}
      <div className="absolute top-[-10%] left-[-10%] w-[50%] h-[50%] rounded-full bg-primary/5 blur-[120px]" />
      <div className="absolute bottom-[-10%] right-[-10%] w-[40%] h-[40%] rounded-full bg-secondary/10 blur-[120px]" />
    </div>
  );
};

/* ────────────────────────────────────────────────────────
   COMPONENTS: ATOMS
   ──────────────────────────────────────────────────────── */

// eslint-disable-next-line no-unused-vars
const StatCounter = ({ value }) => {
  const count = useMotionValue(0);
  const rounded = useTransform(count, (latest) => Math.round(latest));
  useEffect(() => {
    const controls = animate(count, value, { duration: 1.5, ease: "easeOut", delay: 0.5 });
    return controls.stop;
  }, [value, count]);
  return <motion.span>{rounded}</motion.span>;
};

const EventCard = ({ event, index }) => {
  const [liked, setLiked] = useState(false);
  const [likes, setLikes] = useState(event.likes);

  const toggleLike = () => {
    setLiked(!liked);
    setLikes(prev => liked ? prev - 1 : prev + 1);
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 30 }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true, margin: "-50px" }}
      transition={{ duration: 0.5, delay: index * 0.1 }}
    >
      <BentoCard hover className={`p-0 ${CATEGORY_COLORS[event.category] || 'border-l-transparent'} border-l-4`}>
        {/* Header */}
        <div className="p-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-full bg-slate-100 p-0.5 relative">
              <img src={`https://api.dicebear.com/7.x/avataaars/svg?seed=${event.organizer}`} className="w-full h-full rounded-full relative z-10" alt="Org" />
            </div>
            <div>
              <h4 className="text-sm font-bold text-slate-900">{event.organizer}</h4>
              <p className="text-[11px] text-slate-500 font-bold">{event.college} • {event.timestamp}</p>
            </div>
          </div>
          <button className="text-slate-400 hover:text-slate-900 transition-colors">
            <MoreHorizontal className="w-5 h-5" />
          </button>
        </div>

        {/* Poster */}
        <div className="px-4">
          <div className="relative rounded-xl overflow-hidden aspect-video group bg-slate-50 border border-slate-100">
            <img src={event.image} className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-700" alt="Post" />
            <div className="absolute top-3 left-3 flex gap-2">
              <span className="px-2 py-1 rounded-lg bg-white/90 shadow-sm border border-slate-100 text-[10px] font-black uppercase text-slate-900 tracking-widest">
                {event.category}
              </span>
            </div>
          </div>
        </div>

        {/* Info */}
        <div className="p-4 pt-5">
          <h3 className="text-xl font-bold text-slate-900 mb-2 font-display tracking-tight leading-tight">{event.title}</h3>
          <p className="text-sm text-slate-500 line-clamp-2 mb-4 leading-relaxed font-medium">{event.description}</p>
          
          <div className="flex flex-wrap gap-2 mb-4">
            {event.tags.map(tag => (
              <span key={tag} className="px-2 py-0.5 rounded-md bg-slate-50 border border-slate-100 text-[11px] font-bold text-slate-500">#{tag}</span>
            ))}
          </div>

          <div className="bg-slate-50 rounded-xl p-3 flex items-center justify-between gap-4 border border-slate-100">
            <div className="flex items-center gap-4">
              <div className="flex items-center gap-1.5 text-slate-600">
                <Calendar className="w-4 h-4 text-primary" />
                <span className="text-xs font-bold">{event.date}</span>
              </div>
              <div className="flex items-center gap-1.5 text-slate-600">
                <MapPin className="w-4 h-4 text-primary" />
                <span className="text-xs font-bold">{event.college}</span>
              </div>
              <div className="flex items-center gap-1.5 text-slate-600">
                <Trophy className="w-4 h-4 text-[#EAB308]" />
                <span className="text-xs font-bold">{event.prize}</span>
              </div>
            </div>
          </div>
        </div>

        {/* Action Row */}
        <div className="px-4 pb-4 flex items-center justify-between mt-2">
          <div className="flex items-center gap-6">
            <motion.button 
              onClick={toggleLike}
              whileTap={{ scale: 1.6 }}
              className={`flex items-center gap-2 text-sm font-bold ${liked ? 'text-pink-600' : 'text-slate-400'}`}
            >
              <Heart className={`w-5 h-5 ${liked ? 'fill-current' : ''}`} />
              {likes}
            </motion.button>
            <button className="flex items-center gap-2 text-sm font-bold text-slate-400 hover:text-slate-900">
              <MessageCircle className="w-5 h-5" />
              {event.comments}
            </button>
            <button className="text-slate-400 hover:text-slate-900"><Share2 className="w-5 h-5" /></button>
          </div>

          <RippleButton className="px-6 py-2.5 rounded-xl text-xs font-bold uppercase tracking-widest text-white shadow-lg shadow-gray-200">
            Register Now
          </RippleButton>
        </div>
      </BentoCard>
    </motion.div>
  );
};

/* ────────────────────────────────────────────────────────
   COMPONENTS: SIDEBAR
   ──────────────────────────────────────────────────────── */

const Sidebar = ({ activeTab, setActiveTab }) => {
  return (
    <div className="flex flex-col h-full overflow-hidden bg-white/50">
      <div className="flex-1 overflow-y-auto no-scrollbar">
        <div className="flex items-center justify-start gap-[10px] pt-[20px] pb-[16px] px-[16px]">
          <div className="w-10 h-10 rounded-xl bg-gray-900 flex items-center justify-center shadow-lg shadow-gray-200">
            <span className="text-white font-black text-xl italic leading-none">N</span>
          </div>
          <span className="text-[20px] font-bold tracking-tighter text-[#0F0F1A] font-display">Naami</span>
        </div>

        <nav className="space-y-1 px-[8px]">
          {MOCK_DATA.navItems.map(item => (
            <NavItem 
              key={item.id} 
              item={item} 
              active={activeTab === item.id} 
              onClick={setActiveTab} 
            />
          ))}
        </nav>
      </div>

      {/* Redesigned Profile Card */}
      <div 
        className="mt-[12px] mx-[8px] mb-[16px] p-[24px] rounded-[16px] border border-[#E5E7EB] shrink-0" 
        style={{ background: "linear-gradient(135deg, rgba(124, 58, 237, 0.08), rgba(79, 70, 229, 0.08))" }}
      >
        {/* Top Row */}
        <div className="flex items-center gap-[14px]">
          <img 
            src="https://images.unsplash.com/photo-1500648767791-00dcc994a43e?w=100&h=100&fit=crop&crop=face" 
            alt="Profile" 
            className="w-[64px] h-[64px] rounded-full object-cover border-[2px] border-[#7C3AED] bg-white shrink-0"
          />
          <div className="flex-1 min-w-0">
            <h3 className="text-[16px] font-bold text-[#0F0F1A] leading-tight truncate">Ritesh Sharma</h3>
            <p className="text-[12px] text-slate-500 truncate mt-0.5">IIT Bombay</p>
            <p className="text-[11px] text-slate-400 truncate">B.Tech · CSE · '26</p>
          </div>
        </div>

        {/* Skills Row */}
        <div className="flex items-center gap-2 mt-[14px] flex-wrap">
          {['React', 'UI/UX', 'Python'].map(skill => (
            <span key={skill} className="bg-[#F3F0FF] text-[#7C3AED] px-[12px] py-[5px] rounded-full text-[12px] font-bold">
              {skill}
            </span>
          ))}
        </div>

        {/* Stats Row */}
        <div className="flex items-center justify-between mt-[14px] pt-[14px] border-t border-slate-200/50">
          <div className="flex-1 text-center border-r border-slate-200/50">
            <p className="text-[20px] font-bold text-[#0F0F1A] leading-none mb-1">482</p>
            <p className="text-[11px] uppercase tracking-[0.05em] text-slate-500 font-bold">CONNECTIONS</p>
          </div>
          <div className="flex-1 text-center">
            <p className="text-[20px] font-bold text-[#0F0F1A] leading-none mb-1">1250</p>
            <p className="text-[11px] uppercase tracking-[0.05em] text-slate-500 font-bold">POINTS</p>
          </div>
        </div>

        {/* Button */}
        <button className="w-full mt-[14px] py-[12px] rounded-[10px] border border-[#7C3AED] text-[#7C3AED] text-[14px] font-bold transition-colors hover:bg-[#7C3AED] hover:text-white">
          View Profile →
        </button>
      </div>
    </div>
  );
};

/* ────────────────────────────────────────────────────────
   COMPONENTS: CENTER PANEL PAGES
   ──────────────────────────────────────────────────────── */

const HIGHLIGHTS_DATA = [
  { 
    id: 1, name: "Ananya", image: "https://images.unsplash.com/photo-1494790108377-be9c29b29330?w=100&h=100&fit=crop&crop=face", seen: false, time: "2h",
    stories: [
      "https://images.unsplash.com/photo-1494790108377-be9c29b29330?w=100&h=100&fit=crop&crop=face",
      "https://images.unsplash.com/photo-1540575467063-178a50c2df87?w=800&auto=format&fit=crop"
    ]
  },
  { 
    id: 2, name: "Kabir", image: "https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=100&h=100&fit=crop&crop=face", seen: false, time: "3h",
    stories: [
      "https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=100&h=100&fit=crop&crop=face",
      "https://images.unsplash.com/photo-1504384308090-c894fdcc538d?w=800&auto=format&fit=crop"
    ]
  },
  { 
    id: 3, name: "Priya", image: "https://images.unsplash.com/photo-1438761681033-6461ffad8d80?w=100&h=100&fit=crop&crop=face", seen: false, time: "5h",
    stories: [
      "https://images.unsplash.com/photo-1438761681033-6461ffad8d80?w=100&h=100&fit=crop&crop=face",
      "https://images.unsplash.com/photo-1492684223066-81342ee5ff30?w=800&auto=format&fit=crop"
    ]
  },
  { 
    id: 4, name: "Rohan", image: "https://images.unsplash.com/photo-1500648767791-00dcc994a43e?w=100&h=100&fit=crop&crop=face", seen: false, time: "6h",
    stories: [
      "https://images.unsplash.com/photo-1500648767791-00dcc994a43e?w=100&h=100&fit=crop&crop=face",
      "https://images.unsplash.com/photo-1531482615713-2afd69097998?w=800&auto=format&fit=crop"
    ]
  },
  { 
    id: 5, name: "Sneha", image: "https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=100&h=100&fit=crop&crop=face", seen: true, time: "8h",
    stories: [
      "https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=100&h=100&fit=crop&crop=face",
      "https://images.unsplash.com/photo-1511578314322-379afb476865?w=800&auto=format&fit=crop"
    ]
  },
  { id: 6, name: "Arjun", image: "https://images.unsplash.com/photo-1506794778202-cad84cf45f1d?w=100&h=100&fit=crop&crop=face", seen: true, time: "11h", stories: ["https://images.unsplash.com/photo-1506794778202-cad84cf45f1d?w=100&h=100&fit=crop&crop=face"] },
  { id: 7, name: "Meera", image: "https://images.unsplash.com/photo-1517841905240-472988babdf9?w=100&h=100&fit=crop&crop=face", seen: true, time: "14h", stories: ["https://images.unsplash.com/photo-1517841905240-472988babdf9?w=100&h=100&fit=crop&crop=face"] },
  { id: 8, name: "Dev", image: "https://images.unsplash.com/photo-1488426862026-3ee34a7d66df?w=100&h=100&fit=crop&crop=face", seen: true, time: "16h", stories: ["https://images.unsplash.com/photo-1488426862026-3ee34a7d66df?w=100&h=100&fit=crop&crop=face"] },
  { id: 9, name: "Tanvi", image: "https://images.unsplash.com/photo-1524504388940-b1c1722653e1?w=100&h=100&fit=crop&crop=face", seen: true, time: "20h", stories: ["https://images.unsplash.com/photo-1524504388940-b1c1722653e1?w=100&h=100&fit=crop&crop=face"] },
];

const FEED_POSTS = [
  {
    id: 1, user: { name: "Arjun Mehta", college: "IIT Bombay", club: "Tech Club", time: "2h ago", photo: "https://images.unsplash.com/photo-1506794778202-cad84cf45f1d?w=100&h=100&fit=crop&crop=face" },
    caption: "Just shipped 'EcoTrack' — an AI-powered sustainability dashboard we built during the 36-hour Smart India Hackathon! Incredibly proud of our team @Sneha @Rohan @Priya for pushing through the night. We went from zero to a working prototype in under 24 hours, and the judges loved our pitch. Special thanks to @DevClub IITB for the mentorship throughout. This is just the beginning. 🚀 #Hackathon #AI #OpenSource #SmartIndiaHackathon",
    images: ["https://images.unsplash.com/photo-1504384308090-c894fdcc538d?w=600&auto=format&fit=crop", "https://images.unsplash.com/photo-1531482615713-2afd69097998?w=600&auto=format&fit=crop"],
    stats: { likes: 124, comments: 18 },
    eventDetails: { location: "IIT Bombay, Mumbai", category: "Hackathon", attendees: "1,200" }
  },
  {
    id: 2, user: { name: "Isha Kapoor", college: "BITS Pilani", club: "E-Cell", time: "5h ago", photo: "https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=100&h=100&fit=crop&crop=face" },
    caption: "WE WON! 🏆 Incredibly proud of our team for taking 1st place at the Eureka! Startup Summit 2026. Hard work pays off. We pitched our EdTech startup to a panel of 12 investors and came out on top among 200+ teams from across India. The journey from ideation to the final pitch was nothing short of a rollercoaster. Thank you to everyone who believed in us from day one. @Kabir @Dev — we did it! 🎉 #Winner #Entrepreneurship #EurekaStartupSummit #BITS",
    images: ["https://images.unsplash.com/photo-1492684223066-81342ee5ff30?w=600&auto=format&fit=crop", "https://images.unsplash.com/photo-1540575467063-178a50c2df87?w=600&auto=format&fit=crop", "https://images.unsplash.com/photo-1511578314322-379afb476865?w=600&auto=format&fit=crop"],
    stats: { likes: 342, comments: 47 },
    eventDetails: { location: "BITS Pilani, Rajasthan", category: "Competition", attendees: "800" }
  },
  {
    id: 3, user: { name: "Rohan Verma", college: "DTU", club: "Coding Club", time: "8h ago", photo: "https://images.unsplash.com/photo-1500648767791-00dcc994a43e?w=100&h=100&fit=crop&crop=face" },
    caption: "Just wrapped up an amazing 2-day UI/UX Design Bootcamp at BITS Pilani. Learned so much about design systems, user research, and prototyping from industry experts. Built a complete case study from scratch — redesigning the college canteen ordering experience. Huge thanks to the DesignSoc team for organizing this. If you haven't attended a design workshop yet, you're missing out. #UIUXDesign #Workshop #DesignThinking #DTU",
    images: ["https://images.unsplash.com/photo-1531482615713-2afd69097998?w=600&auto=format&fit=crop"],
    stats: { likes: 89, comments: 12 },
    eventDetails: { location: "BITS Pilani, Rajasthan", category: "Workshop", attendees: "120" }
  },
  {
    id: 4, user: { name: "Meera Nair", college: "NIT Trichy", club: "Cultural Society", time: "12h ago", photo: "https://images.unsplash.com/photo-1517841905240-472988babdf9?w=100&h=100&fit=crop&crop=face" },
    caption: "Mood Indigo 2026 was absolutely UNREAL. 🎭 Four days of non-stop performances, competitions, and memories that will last forever. Our dance team placed 2nd in the group choreography event — after 3 months of practice this feels surreal. The energy at IIT Bombay during MI is something you have to experience to believe. Already counting down to next year. @Tanvi @Ananya — you were phenomenal out there! #MoodIndigo #CulturalFest #Dance #NITTrichy",
    images: ["https://images.unsplash.com/photo-1492684223066-81342ee5ff30?w=600&auto=format&fit=crop", "https://images.unsplash.com/photo-1504384308090-c894fdcc538d?w=600&auto=format&fit=crop", "https://images.unsplash.com/photo-1540575467063-178a50c2df87?w=600&auto=format&fit=crop", "https://images.unsplash.com/photo-1511578314322-379afb476865?w=600&auto=format&fit=crop"],
    stats: { likes: 567, comments: 83 },
    eventDetails: { location: "IIT Bombay, Mumbai", category: "Cultural Fest", attendees: "15,000" }
  },
  {
    id: 5, user: { name: "Dev Sharma", college: "NSUT", club: "RoboClub", time: "1d ago", photo: "https://images.unsplash.com/photo-1488426862026-3ee34a7d66df?w=100&h=100&fit=crop&crop=face" },
    caption: "Our robot 'Titan' just qualified for the national finals of Robocon 2026! 🤖 Six months of weekends, late nights, and countless iterations — all worth it for this moment. We competed against 48 teams in the regional round and came out in the top 3. The autonomous navigation challenge was brutal but Titan handled it like a champ. Next stop: national finals in Pune. Let's go! #Robocon #Robotics #NSUT #Engineering",
    images: ["https://images.unsplash.com/photo-1531482615713-2afd69097998?w=600&auto=format&fit=crop", "https://images.unsplash.com/photo-1504384308090-c894fdcc538d?w=600&auto=format&fit=crop"],
    stats: { likes: 203, comments: 31 },
    eventDetails: { location: "NSUT, Delhi", category: "Robotics", attendees: "450" }
  },
  {
    id: 6, user: { name: "Tanvi Reddy", college: "VIT Vellore", club: "Photography Club", time: "1d ago", photo: "https://images.unsplash.com/photo-1524504388940-b1c1722653e1?w=100&h=100&fit=crop&crop=face" },
    caption: "Covered the annual TechFest at IIT Bombay as the official photographer this year and it was an experience unlike any other. 📸 Over 3 days I shot 2000+ photos — from robotics demos to stand-up comedy nights to the hackathon war room at 3am. Here are some of my favorites from the event. Grateful to @TechFestIITB for the opportunity. #Photography #TechFest #CampusLife #VIT",
    images: ["https://images.unsplash.com/photo-1540575467063-178a50c2df87?w=600&auto=format&fit=crop", "https://images.unsplash.com/photo-1492684223066-81342ee5ff30?w=600&auto=format&fit=crop", "https://images.unsplash.com/photo-1531482615713-2afd69097998?w=600&auto=format&fit=crop", "https://images.unsplash.com/photo-1504384308090-c894fdcc538d?w=600&auto=format&fit=crop", "https://images.unsplash.com/photo-1511578314322-379afb476865?w=600&auto=format&fit=crop"],
    stats: { likes: 445, comments: 62 },
    eventDetails: { location: "IIT Bombay, Mumbai", category: "Tech Fest", attendees: "8,000" }
  },
  {
    id: 7, user: { name: "Kabir Singh", college: "IIT Delhi", club: "Entrepreneurship Cell", time: "2d ago", photo: "https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=100&h=100&fit=crop&crop=face" },
    caption: "Represented IIT Delhi at the Inter-IIT Tech Meet 2026 and came back with the gold in the Product Design challenge. 🥇 Our team of 5 worked on redesigning India's public transport ticketing experience — from research to prototype in 48 hours. The competition was fierce, every IIT brought their A-game. But we stayed focused and delivered something we're genuinely proud of. #InterIIT #ProductDesign #IITDelhi #TechMeet",
    images: ["https://images.unsplash.com/photo-1540575467063-178a50c2df87?w=600&auto=format&fit=crop"],
    stats: { likes: 678, comments: 94 },
    eventDetails: { location: "IIT Delhi, Delhi", category: "Tech Meet", attendees: "2,400" }
  },
  {
    id: 8, user: { name: "Ananya Roy", college: "IIT Bombay", club: "DevClub", time: "2d ago", photo: "https://images.unsplash.com/photo-1494790108377-be9c29b29330?w=100&h=100&fit=crop&crop=face" },
    caption: "Just open-sourced our project from HackIITB — a real-time collaborative code editor built with React and WebSockets. 💻 We built this in 24 hours and it actually works really well. The repo already has 200+ stars in 2 days which is insane. If you're into web dev, do check it out and contribute! Link in bio. Huge shoutout to @Arjun for the backend architecture — absolute wizard. #OpenSource #WebDev #HackIITB #React",
    images: ["https://images.unsplash.com/photo-1531482615713-2afd69097998?w=600&auto=format&fit=crop", "https://images.unsplash.com/photo-1504384308090-c894fdcc538d?w=600&auto=format&fit=crop"],
    stats: { likes: 312, comments: 45 },
    eventDetails: { location: "IIT Bombay, Mumbai", category: "Hackathon", attendees: "600" }
  },
  {
    id: 9, user: { name: "Sneha Joshi", college: "Manipal University", club: "Drama Club", time: "3d ago", photo: "https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=100&h=100&fit=crop&crop=face" },
    caption: "Performed in my first ever inter-college theatre competition last weekend at Rendezvous, IIT Delhi. 🎭 We performed an original play on mental health and burnout in college — something close to all our hearts. The audience response was overwhelming. So many people came up to us after saying it resonated with them deeply. Theatre has the power to start conversations that nothing else can. #Theatre #Rendezvous #Drama #MentalHealth #Manipal",
    images: ["https://images.unsplash.com/photo-1492684223066-81342ee5ff30?w=600&auto=format&fit=crop", "https://images.unsplash.com/photo-1511578314322-379afb476865?w=600&auto=format&fit=crop", "https://images.unsplash.com/photo-1540575467063-178a50c2df87?w=600&auto=format&fit=crop"],
    stats: { likes: 189, comments: 27 },
    eventDetails: { location: "IIT Delhi, Delhi", category: "Cultural", attendees: "3,200" }
  },
  {
    id: 10, user: { name: "Priya Mehta", college: "BITS Pilani", club: "Finance Club", time: "3d ago", photo: "https://images.unsplash.com/photo-1438761681033-6461ffad8d80?w=100&h=100&fit=crop&crop=face" },
    caption: "Just got back from the National Finance Summit 2026 in Mumbai where I presented my research paper on 'Crypto Regulation and Student Investment Behavior in India'. 📊 Being selected as one of 20 student speakers from 500+ applicants was already surreal — but having my paper cited by two industry panelists during the keynote was something I never expected. If you're passionate about finance and research, start writing. Submit your work. You never know where it leads. #Finance #Research #NationalSummit #BITS #Investing",
    images: ["https://images.unsplash.com/photo-1511578314322-379afb476865?w=600&auto=format&fit=crop"],
    stats: { likes: 234, comments: 38 },
    eventDetails: { location: "Mumbai", category: "Finance", attendees: "500" }
  }
];

const SuggestedAccountsCard = () => {
  const SUGGESTED = [
    { name: "Vikram Nair", handle: "@vikram_nit", college: "NIT Surathkal", photo: "https://images.unsplash.com/photo-1506794778202-cad84cf45f1d?w=100&h=100&fit=crop&crop=face", mutualsText: "👥 3 mutual connections · Ananya Roy, Kabir Singh +1 more" },
    { name: "Rhea Kapoor", handle: "@rhea_design", college: "Amity University", photo: "https://images.unsplash.com/photo-1517841905240-472988babdf9?w=100&h=100&fit=crop&crop=face", mutualsText: "👥 2 mutual connections · Priya Mehta, Rohan Verma" },
    { name: "Aditya Kumar", handle: "@adi_code", college: "IIT Kanpur", photo: "https://images.unsplash.com/photo-1500648767791-00dcc994a43e?w=100&h=100&fit=crop&crop=face", mutualsText: "👥 4 mutual connections · Arjun Mehta, Dev Sharma +2 more" },
  ];

  return (
    <div className="bg-[#F5F3FF] rounded-[16px] p-[20px] mb-4 border border-[#E8DFF5]">
      <div className="mb-4 flex flex-col gap-1">
        <h3 className="text-[15px] font-bold text-slate-900 leading-tight">✨ People you might know</h3>
        <p className="text-[12px] text-slate-500 font-medium">Based on your interests and connections</p>
      </div>
      <div className="space-y-4">
        {SUGGESTED.map((person, i) => (
          <div key={i} className="flex items-center gap-3">
            <img src={person.photo} className="w-10 h-10 rounded-full object-cover border border-white shadow-sm flex-shrink-0" alt={person.name} />
            <div className="flex-1 min-w-0">
              <h4 className="text-[14px] font-bold text-slate-900 truncate">{person.name}</h4>
              <div className="flex items-center gap-1.5 mt-0.5 mb-1">
                <span className="text-[11px] text-slate-500 truncate">{person.handle}</span>
                <span className="px-1.5 py-0.5 rounded-full bg-white text-[#7C3AED] text-[9px] font-black uppercase tracking-widest whitespace-nowrap shadow-sm border border-[#E8DFF5]">
                  {person.college}
                </span>
              </div>
              <p className="text-[11px] text-slate-500/90 font-medium truncate">{person.mutualsText}</p>
            </div>
            <button className="px-4 py-1.5 rounded-full border border-[#7C3AED] text-[#7C3AED] text-[11px] font-bold uppercase tracking-widest hover:bg-[#7C3AED] hover:text-white transition-colors">
              Follow
            </button>
          </div>
        ))}
      </div>
      <div className="mt-4 flex justify-end">
        <button className="text-[12px] font-bold text-[#7C3AED] hover:underline cursor-pointer">See All Suggestions →</button>
      </div>
    </div>
  );
};

const PostImageGrid = ({ images }) => {
  if (!images || images.length === 0) return null;
  const len = images.length;
  
  if (len === 1) {
    return <img src={images[0]} className="w-full max-h-[500px] rounded-[12px] object-cover border border-slate-100" alt="Post" />;
  }
  if (len === 2) {
    return (
      <div className="grid grid-cols-2 gap-2 h-[260px] max-h-[500px] overflow-hidden rounded-[12px]">
        {images.map((img, i) => (
          <img key={i} src={img} className="w-full h-full object-cover border border-slate-100" alt={`Post ${i+1}`} />
        ))}
      </div>
    );
  }
  if (len === 3) {
    return (
      <div className="grid grid-cols-2 gap-2 h-[340px] max-h-[500px] overflow-hidden rounded-[12px]">
        <img src={images[0]} className="col-span-2 w-full h-full object-cover border border-slate-100" alt="Post 1" />
        <img src={images[1]} className="w-full h-full object-cover border border-slate-100" alt="Post 2" />
        <img src={images[2]} className="w-full h-full object-cover border border-slate-100" alt="Post 3" />
      </div>
    );
  }
  if (len === 4) {
    return (
      <div className="grid grid-cols-2 gap-2 h-[340px] max-h-[500px] overflow-hidden rounded-[12px]">
        {images.map((img, i) => (
          <img key={i} src={img} className="w-full h-full object-cover border border-slate-100" alt={`Post ${i+1}`} />
        ))}
      </div>
    );
  }
  if (len === 5) {
    return (
      <div className="grid grid-cols-3 gap-2 h-[340px] max-h-[500px] overflow-hidden rounded-[12px]">
        <img src={images[0]} className="col-span-2 row-span-2 w-full h-full object-cover border border-slate-100" alt="Post 1" />
        <div className="col-span-1 grid grid-cols-1 grid-rows-2 gap-2 h-full object-cover border border-slate-100">
           <img src={images[1]} className="w-full h-full object-cover border border-slate-100" alt="Post 2" />
           <img src={images[2]} className="w-full h-full object-cover border border-slate-100" alt="Post 3" />
        </div>
      </div>
    );
  }
  return null;
};

const PostCard = ({ post }) => {
  const formatCaption = (text) => {
    return text.split(/(@\w+|#\w+)/g).map((part, i) => {
      if (part.startsWith('@')) return <span key={i} className="text-[#4F46E5] font-bold">{part}</span>;
      if (part.startsWith('#')) return <span key={i} className="text-[#7C3AED] font-bold">{part}</span>;
      return part;
    });
  };

  return (
    <div className="bg-white rounded-[16px] shadow-[0_2px_12px_rgba(0,0,0,0.06)] p-[20px] mb-[16px] group transition-all hover:shadow-[0_4px_24px_rgba(0,0,0,0.08)]">
      {/* Top Row */}
      <div className="flex items-center gap-3 mb-4">
        <img src={post.user.photo} className="w-[44px] h-[44px] rounded-full object-cover border border-slate-100 bg-slate-50 flex-shrink-0" alt={post.user.name} />
        <div className="flex-1 min-w-0">
          <h4 className="text-[15px] font-bold text-slate-900 leading-tight">{post.user.name}</h4>
          <p className="text-[12px] text-slate-500 font-medium leading-tight mt-0.5 truncate">{post.user.college} · {post.user.club}</p>
          <p className="text-[11px] text-slate-400 mt-0.5">{post.user.time}</p>
        </div>
        <button className="text-slate-400 hover:text-slate-600 self-start p-1"><MoreHorizontal className="w-5 h-5" /></button>
      </div>

      {/* Caption */}
      <p className="text-[14px] text-[#1F2937] leading-[1.6] mb-4 whitespace-pre-wrap">
        {formatCaption(post.caption)}
      </p>

      {/* Image Grid */}
      <div className="mb-[12px] overflow-hidden rounded-[12px]">
        <PostImageGrid images={post.images} />
      </div>

      {/* Event Details Strip */}
      {post.eventDetails && (
        <div className="bg-[#F8F7FF] rounded-[10px] py-[10px] px-[14px] my-[12px] flex items-center gap-2 text-[12px] text-slate-500 font-medium">
          <span className="flex items-center gap-1"><MapPin className="w-[14px] h-[14px]" />{post.eventDetails.location}</span>
          <span>·</span>
          <span className="flex items-center gap-1">
            <span className="w-[14px] h-[14px] roundedbg-white text-[12px] flex items-center justify-center p-[2px]">🗂</span>
            {post.eventDetails.category}
          </span>
          <span>·</span>
          <span className="flex items-center gap-1"><Users className="w-[14px] h-[14px]" />{post.eventDetails.attendees} attended</span>
        </div>
      )}

      {/* Action Row */}
      <div className="flex items-center justify-between">
        {[
          { icon: Heart, label: 'Like' },
          { icon: MessageCircle, label: 'Comment' },
          { icon: Bookmark, label: 'Save' },
          { icon: Share2, label: 'Share' }
        ].map((action, i) => (
          <button key={i} className="flex items-center justify-center gap-2 flex-1 py-1.5 text-slate-400 hover:text-[#7C3AED] transition-colors duration-200 group/btn rounded-lg hover:scale-[1.02]">
            <action.icon className="w-[18px] h-[18px] group-hover/btn:fill-current duration-200" />
            <span className="text-[13px] font-bold">{action.label}</span>
          </button>
        ))}
      </div>

      <div className="h-px w-full bg-slate-100 mt-3 mb-2" />
      
      {/* Stats */}
      <div className="flex items-center text-[12px] text-slate-500 font-medium px-1">
        <span>{post.stats.likes} likes</span>
        <span className="mx-2">·</span>
        <span>{post.stats.comments} comments</span>
      </div>
    </div>
  );
};

const HighlightViewer = ({ initialUserIndex, activeRect, data, onClose }) => {
  const [userIndex, setUserIndex] = useState(initialUserIndex);
  const [storyIndex, setStoryIndex] = useState(0);
  const [direction, setDirection] = useState(0); // 1 = forward, -1 = backward
  const [userDirection, setUserDirection] = useState(0); // 1, -1 for user changes

  const user = data[userIndex];
  const stories = user.stories || [user.image];
  const currentStory = stories[storyIndex];

  useEffect(() => {
    // Auto advance after 10s
    const timer = setTimeout(() => {
      handleNext();
    }, 10000);
    return () => clearTimeout(timer);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [userIndex, storyIndex]);

  const handleNext = () => {
    if (storyIndex < stories.length - 1) {
      setDirection(1);
      setUserDirection(0);
      setStoryIndex(prev => prev + 1);
    } else {
      if (userIndex < data.length - 1) {
        setUserDirection(1);
        setDirection(0);
        setStoryIndex(0);
        setUserIndex(prev => prev + 1);
      } else {
        onClose();
      }
    }
  };

  const handlePrev = () => {
    if (storyIndex > 0) {
      setDirection(-1);
      setUserDirection(0);
      setStoryIndex(prev => prev - 1);
    } else {
      if (userIndex > 0) {
        setUserDirection(-1);
        setDirection(0);
        const prevUser = data[userIndex - 1];
        setStoryIndex((prevUser.stories?.length || 1) - 1);
        setUserIndex(prev => prev - 1);
      }
    }
  };

  // User change animation
  const userVariants = {
    initial: (dir) => ({
      scale: dir > 0 ? 0.85 : 1,
      opacity: 0,
      transition: { duration: 0.2 }
    }),
    animate: {
      scale: 1,
      opacity: 1,
      transition: { duration: 0.2 }
    },
    exit: (dir) => ({
      scale: dir > 0 ? 1 : 0.85,
      opacity: 0,
      transition: { duration: 0.2 }
    })
  };

  // Story change animation
  const storyVariants = {
    initial: (dir) => ({
      x: dir > 0 ? '100%' : '-100%',
      transition: { duration: 0.25, ease: "easeInOut" }
    }),
    animate: {
      x: '0%',
      transition: { duration: 0.25, ease: "easeInOut" }
    },
    exit: (dir) => ({
      x: dir > 0 ? '-100%' : '100%',
      transition: { duration: 0.25, ease: "easeInOut" }
    })
  };

  const clipStart = activeRect ? `circle(28px at ${activeRect.x + 28}px ${activeRect.y + 28}px)` : 'circle(150% at 50% 50%)';
  const clipEnd = activeRect ? `circle(150% at ${activeRect.x + 28}px ${activeRect.y + 28}px)` : 'circle(150% at 50% 50%)';

  return (
    <motion.div 
      initial={{ opacity: 0 }} 
      animate={{ opacity: 1 }} 
      exit={{ opacity: 0 }}
      transition={{ duration: 0.3 }}
      className="fixed inset-0 z-[100] bg-black/95 backdrop-blur-sm flex items-center justify-center"
      style={{ touchAction: 'none' }}
    >
      <motion.div 
        initial={{ clipPath: clipStart }}
        animate={{ clipPath: clipEnd }}
        exit={{ clipPath: clipStart }}
        transition={{ duration: 0.35, ease: [0.34, 1.56, 0.64, 1] }}
        className="relative w-full max-w-[380px] h-[680px] mx-auto rounded-[20px] overflow-hidden bg-black shadow-2xl" 
      >
        <AnimatePresence initial={false} custom={userDirection} mode="wait">
          <motion.div
            key={userIndex}
            custom={userDirection}
            variants={userDirection !== 0 ? userVariants : { animate: { scale: 1, opacity: 1 } }}
            initial="initial"
            animate="animate"
            exit="exit"
            className="absolute inset-0 w-full h-full"
          >
            <AnimatePresence initial={false} custom={direction}>
              <motion.div
                key={`${userIndex}-${storyIndex}`}
                custom={direction}
                variants={direction !== 0 ? storyVariants : { animate: { x: '0%' } }}
                initial="initial"
                animate="animate"
                exit="exit"
                className="absolute inset-0 w-full h-full"
              >
                <img src={currentStory} className="w-full h-full object-cover" alt={`Story by ${user.name}`} />
              </motion.div>
            </AnimatePresence>
          </motion.div>
        </AnimatePresence>

        {/* Top Overlay */}
        <div className="absolute top-0 left-0 w-full h-[120px] bg-gradient-to-b from-black/50 to-transparent pointer-events-auto z-10 p-[12px] flex flex-col gap-[12px]">
          {/* Progress Bars */}
          <div className="flex gap-[3px] w-full">
            {stories.map((_, i) => (
              <div key={i} className="h-[3px] rounded-[2px] bg-white/30 flex-1 relative overflow-hidden">
                <div 
                  className={`absolute inset-y-0 left-0 bg-white ${
                    i < storyIndex ? 'w-full' : i > storyIndex ? 'w-0' : 'w-0'
                  }`}
                  style={{
                    animation: i === storyIndex ? 'fillBar 10s linear forwards' : 'none'
                  }}
                  key={`${userIndex}-${storyIndex}-${i}`} // resets animation
                />
              </div>
            ))}
          </div>

          {/* User Info & Close */}
          <div className="flex items-center gap-3 w-full justify-between">
            <div className="flex items-center gap-3">
              <img src={user.image} className="w-[32px] h-[32px] rounded-full border border-white/20 object-cover" alt="Avatar" />
              <div className="flex flex-col">
                <h4 className="text-sm font-bold text-white leading-tight drop-shadow-md">{user.name}</h4>
                <p className="text-[11px] text-white/70 font-medium mt-0.5 drop-shadow-md">{user.time}</p>
              </div>
            </div>
            <button onClick={onClose} className="text-white hover:text-white/70 p-2 font-bold text-[24px] cursor-pointer">✕</button>
          </div>
        </div>

        {/* Navigation Zones */}
        <div className="absolute inset-y-0 left-0 w-[35%] z-[5] cursor-pointer" onClick={handlePrev} />
        <div className="absolute inset-y-0 right-0 w-[35%] z-[5] cursor-pointer" onClick={handleNext} />
      </motion.div>
      <style dangerouslySetInnerHTML={{__html: `
        @keyframes fillBar {
          from { width: 0%; }
          to { width: 100%; }
        }
      `}} />
    </motion.div>
  );
};

const FeedPage = () => {
  const [activeHighlightUserIndex, setActiveHighlightUserIndex] = useState(null);
  const [activeRect, setActiveRect] = useState(null);

  const openHighlight = (index, e) => {
    const rect = e.currentTarget.getBoundingClientRect();
    setActiveRect(rect);
    setActiveHighlightUserIndex(index);
  };

  return (
    <div className="space-y-8 pb-20">
      <AnimatePresence>
        {activeHighlightUserIndex !== null && (
          <HighlightViewer 
            initialUserIndex={activeHighlightUserIndex}
            activeRect={activeRect}
            data={HIGHLIGHTS_DATA}
            onClose={() => setActiveHighlightUserIndex(null)}
          />
        )}
      </AnimatePresence>

      {/* HIGHLIGHTS STRIP */}
      <section>
        <div className="flex items-center justify-between mb-5">
          <h2 className="text-sm font-black text-slate-900 uppercase tracking-[0.2em] flex items-center gap-2">
            ✨ HIGHLIGHTS
          </h2>
        </div>
        
        <div className="flex gap-4 overflow-x-auto no-scrollbar pb-2 -mx-2 px-2">
          {/* Post Moment Circle */}
          <div className="flex flex-col items-center gap-2 cursor-pointer group flex-shrink-0">
            <div className="w-[56px] h-[56px] rounded-full p-[2px] bg-gradient-to-tr from-[#7C3AED] to-pink-500 hover:scale-105 transition-transform">
              <div className="w-full h-full rounded-full bg-white p-[2px]">
                <div className="w-full h-full rounded-full bg-gradient-to-tr from-[#7C3AED] to-purple-500 flex items-center justify-center">
                  <Zap className="w-6 h-6 text-white group-hover:scale-110 transition-transform" />
                </div>
              </div>
            </div>
            <span className="text-[11px] font-medium text-slate-500 truncate w-[56px] text-center">Post</span>
          </div>

          {/* User Highlights */}
          {HIGHLIGHTS_DATA.map((highlight, index) => (
            <div key={highlight.id} onClick={(e) => openHighlight(index, e)} className="flex flex-col items-center gap-2 cursor-pointer group flex-shrink-0">
              <div className={`w-[56px] h-[56px] rounded-full p-[2px] ${highlight.seen ? 'bg-slate-300' : 'bg-gradient-to-tr from-[#7C3AED] to-pink-500'} group-hover:scale-105 transition-transform`}>
                <div className="w-full h-full rounded-full bg-white p-[2px]">
                  <img src={highlight.image} className="w-full h-full rounded-full object-cover" alt={highlight.name} />
                </div>
              </div>
              <span className="text-[11px] font-medium text-slate-500 truncate w-[56px] text-center">{highlight.name}</span>
            </div>
          ))}
        </div>
      </section>

      {/* DISCOVERY FEED */}
      <section>
        <div className="h-px w-full bg-[#E5E7EB] my-[12px]" />
        
        <div className="flex flex-col">
          {FEED_POSTS.map((post, i) => (
            <React.Fragment key={post.id}>
              <PostCard post={post} />
              {i === 4 && <SuggestedAccountsCard />}
            </React.Fragment>
          ))}
        </div>
      </section>
    </div>
  );
};

/* ────────────────────────────────────────────────────────
   COMPONENTS: RIGHT PANEL
   ──────────────────────────────────────────────────────── */

/* ────────────────────────────────────────────────────────
   COMPONENTS: EXPLORE PAGE
   ──────────────────────────────────────────────────────── */

const ExplorePage = () => {
  const [activeCategory, setActiveCategory] = useState("All");
  const [isExpanded, setIsExpanded] = useState(false);
  const [currentSlide, setCurrentSlide] = useState(0);

  const FEATURED_EVENTS = [
    { id: 1, title: "Smart India Hackathon", org: "Govt. of India", location: "Pan India", date: "Apr 18", prize: "₹1,00,000", category: "Hackathons", image: "https://images.unsplash.com/photo-1504384308090-c894fdcc538d?w=1200&auto=format&fit=crop" },
    { id: 2, title: "Mood Indigo 2026", org: "IIT Bombay", location: "Mumbai", date: "Mar 22", prize: "Free Entry", category: "Cultural", image: "https://images.unsplash.com/photo-1492684223066-81342ee5ff30?w=1200&auto=format&fit=crop" },
    { id: 3, title: "Eureka! Startup Summit", org: "E-Cell IITB", location: "Mumbai", date: "Apr 25", prize: "₹50,000", category: "Competitions", image: "https://images.unsplash.com/photo-1540575467063-178a50c2df87?w=1200&auto=format&fit=crop" },
    { id: 4, title: "UI/UX Design Bootcamp", org: "BITS Pilani", location: "Pilani", date: "Apr 5", prize: "Certificate", category: "Workshops", image: "https://images.unsplash.com/photo-1531482615713-2afd69097998?w=1200&auto=format&fit=crop" },
    { id: 5, title: "TechKriti '26", org: "IIT Kanpur", location: "Kanpur", date: "Apr 20", prize: "₹75,000", category: "Hackathons", image: "https://images.unsplash.com/photo-1511578314322-379afb476865?w=1200&auto=format&fit=crop" }
  ];

  const CATEGORIES = [
    { label: "All" }, 
    { label: "Hackathons" }, 
    { label: "Cultural" }, 
    { label: "Workshops" }, 
    { label: "Annual Fests" }, 
    { label: "Project Showcase" }, 
    { label: "Competitions" }, 
    { label: "Talks" }, 
    { label: "Networking" }
  ];

  const ALL_EVENTS = [
    { id: 1, title: "Smart India Hackathon", org: "Govt. of India", location: "Pan India", date: "Apr 18", category: "Hackathons", image: "https://images.unsplash.com/photo-1504384308090-c894fdcc538d?w=600&auto=format&fit=crop" },
    { id: 2, title: "Mood Indigo 2026", org: "IIT Bombay", location: "Mumbai", date: "Mar 22", category: "Cultural", image: "https://images.unsplash.com/photo-1492684223066-81342ee5ff30?w=600&auto=format&fit=crop" },
    { id: 3, title: "UI/UX Bootcamp", org: "BITS Pilani", location: "Pilani", date: "Apr 5", category: "Workshops", image: "https://images.unsplash.com/photo-1531482615713-2afd69097998?w=600&auto=format&fit=crop" },
    { id: 4, title: "TechKriti '26", org: "IIT Kanpur", location: "Kanpur", date: "Apr 20", category: "Hackathons", image: "https://images.unsplash.com/photo-1511578314322-379afb476865?w=600&auto=format&fit=crop" },
    { id: 5, title: "Eureka! Startup Summit", org: "E-Cell IITB", location: "Mumbai", date: "Apr 25", category: "Competitions", image: "https://images.unsplash.com/photo-1540575467063-178a50c2df87?w=600&auto=format&fit=crop" },
    { id: 6, title: "Robocon 2026", org: "NSUT", location: "Delhi", date: "May 2", category: "Competitions", image: "https://images.unsplash.com/photo-1504384308090-c894fdcc538d?w=600&auto=format&fit=crop" },
    { id: 7, title: "Spring Fest 2026", org: "Bennett University", location: "Greater Noida", date: "Apr 25", category: "Cultural", image: "https://images.unsplash.com/photo-1492684223066-81342ee5ff30?w=600&auto=format&fit=crop" },
    { id: 8, title: "Design Hackathon", org: "NID Ahmedabad", location: "Ahmedabad", date: "Apr 12", category: "Hackathons", image: "https://images.unsplash.com/photo-1531482615713-2afd69097998?w=600&auto=format&fit=crop" },
    { id: 9, title: "Code Relay 3.0", org: "DTU", location: "Delhi", date: "Apr 28", category: "Hackathons", image: "https://images.unsplash.com/photo-1511578314322-379afb476865?w=600&auto=format&fit=crop" },
    { id: 10, title: "Rendezvous 2026", org: "IIT Delhi", location: "Delhi", date: "Nov 10", category: "Cultural", image: "https://images.unsplash.com/photo-1492684223066-81342ee5ff30?w=600&auto=format&fit=crop" },
    { id: 11, title: "Shaastra 2026", org: "IIT Madras", location: "Chennai", date: "Jan 15", category: "Annual Fests", image: "https://images.unsplash.com/photo-1511578314322-379afb476865?w=600&auto=format&fit=crop" },
    { id: 12, title: "Kshitij 2026", org: "IIT Kharagpur", location: "Kolkata", date: "Feb 8", category: "Annual Fests", image: "https://images.unsplash.com/photo-1504384308090-c894fdcc538d?w=600&auto=format&fit=crop" },
    { id: 13, title: "Antaragni 2026", org: "IIT Kanpur", location: "Kanpur", date: "Oct 20", category: "Cultural", image: "https://images.unsplash.com/photo-1492684223066-81342ee5ff30?w=600&auto=format&fit=crop" },
    { id: 14, title: "Technovanza", org: "VJTI Mumbai", location: "Mumbai", date: "Dec 5", category: "Annual Fests", image: "https://images.unsplash.com/photo-1511578314322-379afb476865?w=600&auto=format&fit=crop" },
    { id: 15, title: "E-Summit 2026", org: "IIT Bombay", location: "Mumbai", date: "Mar 10", category: "Networking", image: "https://images.unsplash.com/photo-1540575467063-178a50c2df87?w=600&auto=format&fit=crop" }
  ];

  const COLLEGES = [
    { name: "IIT Bombay", events: 6, image: "https://images.unsplash.com/photo-1562774053-701939374585?w=400&auto=format&fit=crop" },
    { name: "BITS Pilani", events: 4, image: "https://images.unsplash.com/photo-1607237138185-eedd9c632b0b?w=400&auto=format&fit=crop" },
    { name: "DTU", events: 3, image: "https://images.unsplash.com/photo-1592303637753-ce1e6b8b5e13?w=400&auto=format&fit=crop" },
    { name: "IIT Delhi", events: 5, image: "https://images.unsplash.com/photo-1541339907198-e08756dedf3f?w=400&auto=format&fit=crop" },
    { name: "Bennett University", events: 2, image: "https://images.unsplash.com/photo-1580582932707-520aed937b7b?w=400&auto=format&fit=crop" },
    { name: "VIT Vellore", events: 7, image: "https://images.unsplash.com/photo-1564981797816-1043664bf78d?w=400&auto=format&fit=crop" }
  ];

  useEffect(() => {
    const timer = setInterval(() => {
      setCurrentSlide((prev) => (prev + 1) % FEATURED_EVENTS.length);
    }, 5000);
    return () => clearInterval(timer);
  }, []);

  const filteredEvents = ALL_EVENTS.filter(event => activeCategory === "All" || event.category === activeCategory);
  // Show 6 by default or 12 if expanded
  const maxEvents = filteredEvents.slice(0, 12);
  const displayedEvents = isExpanded ? maxEvents : filteredEvents.slice(0, 6);

  return (
    <div className="space-y-0 pb-20">
      {/* 🎠 SECTION 1 — Featured Events Carousel */}
      <div className="w-full h-[280px] rounded-[20px] overflow-hidden relative" style={{ marginBottom: '24px' }}>
        <AnimatePresence mode="wait">
          <motion.div
            key={currentSlide}
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            transition={{ duration: 0.5 }}
            className="absolute inset-0"
          >
            <img 
              src={FEATURED_EVENTS[currentSlide].image} 
              alt={FEATURED_EVENTS[currentSlide].title} 
              className="w-full h-full object-cover" 
            />
            <div className="absolute inset-0" style={{ background: 'linear-gradient(to right, rgba(0,0,0,0.75) 40%, transparent 100%)' }}>
              <div className="absolute top-[20px] left-[20px] bg-[#7C3AED] text-white text-[12px] px-4 py-1.5 rounded-full font-bold">
                {FEATURED_EVENTS[currentSlide].category}
              </div>
              <div className="absolute left-[20px] bottom-[20px] flex flex-col">
                <h2 className="text-white font-[800] text-[24px]">{FEATURED_EVENTS[currentSlide].title}</h2>
                <p className="text-white/70 text-[13px] mt-1">{FEATURED_EVENTS[currentSlide].org} · {FEATURED_EVENTS[currentSlide].location}</p>
                <p className="text-white text-[12px] mt-2 font-bold tracking-wide">
                  📅 {FEATURED_EVENTS[currentSlide].date} · 🏆 {FEATURED_EVENTS[currentSlide].prize}
                </p>
                <div className="flex gap-3 mt-4">
                  <button className="bg-white text-[#0F0F1A] font-bold text-[13px] px-5 py-2.5 rounded-full transition-transform hover:scale-105">
                    Register Now →
                  </button>
                  <button className="bg-transparent border border-white text-white font-bold text-[13px] px-5 py-2.5 rounded-full transition-colors hover:bg-white/10">
                    Visit Event →
                  </button>
                </div>
              </div>
            </div>
          </motion.div>
        </AnimatePresence>
        
        {/* Dot Indicators */}
        <div className="absolute right-[20px] bottom-[20px] flex items-center gap-2 z-10">
          {FEATURED_EVENTS.map((_, i) => (
            <div 
              key={i} 
              className={`h-[6px] rounded-full bg-white transition-all duration-300 ${currentSlide === i ? 'w-[20px] opacity-100' : 'w-[6px] opacity-50'}`} 
            />
          ))}
        </div>
      </div>

      {/* 🔍 SECTION 2 — Search Bar */}
      <div 
        className="w-full rounded-full bg-white border border-[#E5E7EB] flex items-center focus-within:border-[#7C3AED] focus-within:shadow-[0_0_10px_rgba(124,58,237,0.15)] transition-all relative"
        style={{ padding: '0 16px 0 44px', marginTop: '8px', marginBottom: '20px', height: '48px' }}
      >
        <Search className="w-5 h-5 text-slate-400 absolute" style={{ left: '16px', top: '50%', transform: 'translateY(-50%)' }} />
        <input 
          type="text" 
          placeholder="Search events, colleges, clubs..." 
          className="flex-1 bg-transparent border-none outline-none text-[14px] text-[#0F0F1A] placeholder-slate-400 w-full"
          style={{ height: '48px', lineHeight: '48px' }}
        />
      </div>

      {/* 🏷 SECTION 3 — Category Filter Tabs */}
      <div className="flex items-center gap-2 overflow-x-auto no-scrollbar pb-4 mb-4" style={{ marginTop: '20px' }}>
        {CATEGORIES.map(cat => (
          <button 
            key={cat.label}
            onClick={() => { setActiveCategory(cat.label); setIsExpanded(false); }}
            className={`px-[16px] py-[7px] rounded-full text-[13px] font-bold whitespace-nowrap transition-all duration-200
              ${activeCategory === cat.label 
                ? 'bg-[#7C3AED] text-white border border-[#7C3AED]' 
                : 'bg-white text-slate-500 border border-[#E5E7EB] hover:bg-slate-50 hover:text-slate-900'
              }`}
          >
            {cat.label}
          </button>
        ))}
      </div>

      {/* 📋 SECTION 4 — Event Cards Grid */}
      <motion.div layout className="grid grid-cols-2 gap-[16px]">
        <AnimatePresence>
          {displayedEvents.map((event, index) => (
            <motion.div 
              key={event.id}
              layout
              initial={{ opacity: 0, scale: 0.9, y: 20 }}
              animate={{ opacity: 1, scale: 1, y: 0 }}
              exit={{ opacity: 0, scale: 0.9, y: 20 }}
              transition={{ duration: 0.25, delay: (index % 3) * 0.05 }}
              className="w-full h-[240px] bg-white rounded-[16px] shadow-[0_2px_8px_rgba(0,0,0,0.04)] hover:shadow-[0_8px_16px_rgba(124,58,237,0.1)] hover:-translate-y-1 transition-all overflow-hidden group cursor-pointer border border-slate-100"
            >
              <div className="relative w-full h-[150px] overflow-hidden rounded-t-[16px]">
                <img 
                  src={event.image} 
                  alt={event.title} 
                  className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-500" 
                />
                <div className="absolute top-2 left-2 bg-white text-[#0F0F1A] px-[8px] py-[4px] rounded-full text-[11px] font-bold shadow-sm flex items-center">
                  {event.category}
                </div>
              </div>
              <div className="p-[12px] px-[14px] h-[90px] flex flex-col justify-between">
                <div>
                  <h3 className="font-bold text-[14px] text-[#0F0F1A] truncate">{event.title}</h3>
                  <p className="text-[12px] text-slate-500 truncate mt-0.5">{event.org} · {event.location}</p>
                </div>
                <div className="flex items-center justify-between mt-auto">
                  <span className="text-[10px] font-bold text-slate-600 bg-slate-100/80 rounded-md px-2 py-0.5">{event.date}</span>
                  <span className="text-[11px] font-bold text-[#7C3AED]">Visit →</span>
                </div>
              </div>
            </motion.div>
          ))}
        </AnimatePresence>
      </motion.div>

      {/* ⬇️ SECTION 5 — Show More */}
      {filteredEvents.length > 6 && (
        <div className="flex justify-center" style={{ marginTop: '32px', marginBottom: '32px' }}>
          <button 
            onClick={() => setIsExpanded(!isExpanded)}
            className="flex items-center gap-2 border border-[#7C3AED] text-[#7C3AED] rounded-full px-[28px] py-[10px] text-[13px] font-bold hover:bg-[#7C3AED] hover:text-white transition-colors"
          >
            {isExpanded ? 'Show Less' : 'Show More'}
            <motion.div
               animate={{ rotate: isExpanded ? 180 : 0 }}
               transition={{ duration: 0.3 }}
            >
               <ArrowDown className="w-4 h-4" />
            </motion.div>
          </button>
        </div>
      )}

      {/* 🎓 SECTION 6 — Colleges Near You */}
      <div className="pb-[24px]" style={{ marginTop: '32px' }}>
        <h2 className="text-[14px] font-black text-[#0F0F1A] uppercase tracking-[0.2em]" style={{ marginBottom: '16px' }}>
          Colleges Near You
        </h2>
        <div className="flex items-center gap-[12px] overflow-x-auto no-scrollbar py-2">
          {COLLEGES.map((college, i) => (
            <motion.div
              key={i}
              whileHover={{ y: -3 }}
              className="w-[140px] h-[160px] flex-shrink-0 bg-white rounded-[16px] overflow-hidden shadow-[0_2px_8px_rgba(0,0,0,0.04)] hover:shadow-[0_8px_16px_rgba(124,58,237,0.1)] transition-shadow cursor-pointer border border-slate-100 flex flex-col"
            >
              <div className="h-[80px] w-full overflow-hidden">
                <img 
                  src={college.image} 
                  alt={college.name} 
                  className="w-full h-full object-cover"
                />
              </div>
              <div className="p-[8px] px-[10px] flex flex-col justify-center flex-1">
                <h3 className="font-bold text-[12px] text-[#0F0F1A] truncate">{college.name}</h3>
                <p className="text-[11px] text-[#7C3AED]/80 font-bold mt-1">{college.events} upcoming events</p>
              </div>
            </motion.div>
          ))}
        </div>
      </div>
    </div>
  );
};

/* ────────────────────────────────────────────────────────
   COMPONENTS: REELS PAGE
   ──────────────────────────────────────────────────────── */

const ReelsPage = () => {
  const [activeCategory, setActiveCategory] = useState("All");
  const [visibleCount, setVisibleCount] = useState(12);
  const [overlayReelIndex, setOverlayReelIndex] = useState(null);

  const CATEGORIES = ["All", "Hackathons", "Cultural", "Workshops", "Annual Fests", "Competitions", "Talks"];

  const REELS_DATA = [
    { id: 1, title: "Smart India Hackathon Highlights", org: "IIT Bombay", duration: "0:42", category: "Hackathons", image: "https://images.unsplash.com/photo-1504384308090-c894fdcc538d?w=400&auto=format&fit=crop", posterName: "Tech Club", avatar: "https://images.unsplash.com/photo-1506794778202-cad84cf45f1d?w=100&h=100&fit=crop&crop=face" },
    { id: 2, title: "Mood Indigo Opening Ceremony", org: "IIT Bombay", duration: "1:15", category: "Cultural", image: "https://images.unsplash.com/photo-1492684223066-81342ee5ff30?w=400&auto=format&fit=crop", posterName: "Cultural Society", avatar: "https://images.unsplash.com/photo-1494790108377-be9c29b29330?w=100&h=100&fit=crop&crop=face" },
    { id: 3, title: "UI/UX Bootcamp Day 1", org: "BITS Pilani", duration: "0:58", category: "Workshops", image: "https://images.unsplash.com/photo-1531482615713-2afd69097998?w=400&auto=format&fit=crop", posterName: "DesignSoc", avatar: "https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=100&h=100&fit=crop&crop=face" },
    { id: 4, title: "TechKriti '26 Finals", org: "IIT Kanpur", duration: "1:30", category: "Competitions", image: "https://images.unsplash.com/photo-1511578314322-379afb476865?w=400&auto=format&fit=crop", posterName: "RoboClub", avatar: "https://images.unsplash.com/photo-1500648767791-00dcc994a43e?w=100&h=100&fit=crop&crop=face" },
    { id: 5, title: "Eureka! Startup Summit", org: "IIT Bombay", duration: "0:55", category: "Competitions", image: "https://images.unsplash.com/photo-1540575467063-178a50c2df87?w=400&auto=format&fit=crop", posterName: "E-Cell IITB", avatar: "https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=100&h=100&fit=crop&crop=face" },
    { id: 6, title: "Robocon 2026 Qualifiers", org: "NSUT", duration: "2:10", category: "Competitions", image: "https://images.unsplash.com/photo-1504384308090-c894fdcc538d?w=400&auto=format&fit=crop", posterName: "RoboClub", avatar: "https://images.unsplash.com/photo-1438761681033-6461ffad8d80?w=100&h=100&fit=crop&crop=face" },
    { id: 7, title: "Spring Fest Dance Finals", org: "Bennett University", duration: "1:05", category: "Cultural", image: "https://images.unsplash.com/photo-1492684223066-81342ee5ff30?w=400&auto=format&fit=crop", posterName: "Fest Committee", avatar: "https://images.unsplash.com/photo-1517841905240-472988babdf9?w=100&h=100&fit=crop&crop=face" },
    { id: 8, title: "Design Hackathon Pitches", org: "NID Ahmedabad", duration: "0:48", category: "Hackathons", image: "https://images.unsplash.com/photo-1531482615713-2afd69097998?w=400&auto=format&fit=crop", posterName: "Design Club", avatar: "https://images.unsplash.com/photo-1524504388940-b1c1722653e1?w=100&h=100&fit=crop&crop=face" },
    { id: 9, title: "Code Relay Winners", org: "DTU", duration: "0:37", category: "Hackathons", image: "https://images.unsplash.com/photo-1511578314322-379afb476865?w=400&auto=format&fit=crop", posterName: "Coding Club", avatar: "https://images.unsplash.com/photo-1488426862026-3ee34a7d66df?w=100&h=100&fit=crop&crop=face" },
    { id: 10, title: "Rendezvous Night Concert", org: "IIT Delhi", duration: "3:20", category: "Cultural", image: "https://images.unsplash.com/photo-1540575467063-178a50c2df87?w=400&auto=format&fit=crop", posterName: "Rendezvous", avatar: "https://images.unsplash.com/photo-1506794778202-cad84cf45f1d?w=100&h=100&fit=crop&crop=face" },
    { id: 11, title: "Shaastra 2026 Robotics", org: "IIT Madras", duration: "1:45", category: "Competitions", image: "https://images.unsplash.com/photo-1504384308090-c894fdcc538d?w=400&auto=format&fit=crop", posterName: "Shaastra", avatar: "https://images.unsplash.com/photo-1494790108377-be9c29b29330?w=100&h=100&fit=crop&crop=face" },
    { id: 12, title: "E-Summit Keynote Highlights", org: "IIT Bombay", duration: "2:30", category: "Talks", image: "https://images.unsplash.com/photo-1492684223066-81342ee5ff30?w=400&auto=format&fit=crop", posterName: "E-Cell IITB", avatar: "https://images.unsplash.com/photo-1500648767791-00dcc994a43e?w=100&h=100&fit=crop&crop=face" }
  ];

  const filteredReels = REELS_DATA.filter(reel => activeCategory === "All" || reel.category === activeCategory);
  const displayedReels = filteredReels.slice(0, visibleCount);

  useEffect(() => {
    if (overlayReelIndex === null) return;
    const handleKeyDown = (e) => {
      if (e.key === 'ArrowLeft' && overlayReelIndex > 0) setOverlayReelIndex(prev => prev - 1);
      if (e.key === 'ArrowRight' && overlayReelIndex < filteredReels.length - 1) setOverlayReelIndex(prev => prev + 1);
      if (e.key === 'Escape') setOverlayReelIndex(null);
    };
    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [overlayReelIndex, filteredReels.length]);

  return (
    <div className="w-full">
      {/* 🎬 PAGE HEADER */}
      <div className="mb-[24px]">
        <h1 className="text-[24px] font-bold text-[#0F0F1A]">Discover</h1>
        <p className="text-[14px] text-slate-500 mt-1">Event reels from across India</p>
      </div>

      {/* 🗂 CATEGORY FILTER TABS */}
      <div className="flex items-center gap-2 overflow-x-auto no-scrollbar pb-2 mb-[20px]">
        {CATEGORIES.map(cat => (
          <button 
            key={cat}
            onClick={() => { setActiveCategory(cat); setVisibleCount(12); setOverlayReelIndex(null); }}
            className={`px-[16px] py-[7px] rounded-full text-[13px] font-bold whitespace-nowrap transition-all duration-200
              ${activeCategory === cat
                ? 'bg-[#7C3AED] text-white border border-[#7C3AED]' 
                : 'bg-white text-slate-500 border border-[#E5E7EB] hover:bg-slate-50 hover:text-slate-900'
              }`}
          >
            {cat}
          </button>
        ))}
      </div>

      {/* 🎴 REELS GRID */}
      <div className="grid grid-cols-3 gap-[8px]">
        <AnimatePresence>
          {displayedReels.map((reel, index) => (
            <motion.div 
              key={reel.id}
              layout
              initial={{ opacity: 0, scale: 0.95 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ duration: 0.25, delay: (index % 3) * 0.05 }}
              onClick={() => setOverlayReelIndex(index)}
              className="flex flex-col bg-white w-full rounded-[12px] border border-[#E5E7EB] overflow-hidden cursor-pointer group shadow-sm transition-shadow hover:shadow-md"
            >
              {/* Always Visible Header Strip */}
              <div className="bg-white flex items-center gap-[8px] px-[10px] py-[8px]">
                <img src={reel.avatar} alt={reel.posterName} className="w-[28px] h-[28px] rounded-full object-cover shrink-0" />
                <div className="flex flex-col justify-center">
                  <span className="text-[#0F0F1A] font-bold text-[12px] leading-tight">{reel.posterName}</span>
                  <span className="text-[#6B7280] font-medium text-[10px] leading-tight mt-0.5">{reel.org}</span>
                </div>
              </div>

              {/* Thumbnail Container */}
              <div className="relative w-full aspect-[9/16] overflow-hidden">
                <img 
                  src={reel.image} 
                  alt={reel.title} 
                  className="w-full h-full object-cover transition-transform duration-500 group-hover:scale-[1.02]"
                />
                {/* Always visible duration + play indicator top-right */}
                <div className="absolute top-[8px] right-[8px] flex items-center gap-1.5 bg-black/60 backdrop-blur-md px-2 py-1 rounded-full">
                  <Play className="w-[10px] h-[10px] text-white fill-white" />
                  <span className="text-[11px] font-bold text-white leading-none">{reel.duration}</span>
                </div>
                
                {/* Hover Overlay */}
                <div className="absolute inset-0 bg-black/0 group-hover:bg-black/30 transition-colors duration-200 flex flex-col justify-between p-[12px]">
                  <div />
                  {/* Center Play Button Overlay */}
                  <div className="absolute inset-0 flex items-center justify-center opacity-0 group-hover:opacity-100 transition-opacity duration-200">
                    <div className="w-[48px] h-[48px] rounded-full border-2 border-white/80 bg-white/20 backdrop-blur-sm flex items-center justify-center">
                      <Play className="w-[20px] h-[20px] text-white fill-white ml-1" />
                    </div>
                  </div>
                  {/* Bottom info overlay */}
                  <div className="translate-y-[20px] opacity-0 group-hover:translate-y-0 group-hover:opacity-100 transition-all duration-300 relative z-10 bottom-0 pb-1">
                    <h3 className="text-white font-bold text-[13px] leading-tight line-clamp-2 drop-shadow-md">{reel.title}</h3>
                    <p className="text-white/80 text-[11px] font-bold mt-1 drop-shadow-sm">{reel.org}</p>
                  </div>
                </div>
              </div>
            </motion.div>
          ))}
        </AnimatePresence>
      </div>

      {filteredReels.length > visibleCount && (
        <div className="flex justify-center mt-[32px] mb-[32px]">
          <button 
            onClick={() => setVisibleCount(prev => prev + 12)}
            className="flex items-center gap-2 border border-[#7C3AED] text-[#7C3AED] rounded-full px-[28px] py-[10px] text-[13px] font-bold hover:bg-[#7C3AED] hover:text-white transition-colors"
          >
            Load More
          </button>
        </div>
      )}

      {/* ▶️ REEL VIEWER FULL SCREEN OVERLAY */}
      <AnimatePresence>
        {overlayReelIndex !== null && (
          <motion.div 
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            transition={{ duration: 0.25 }}
            onClick={() => setOverlayReelIndex(null)}
            className="fixed inset-0 z-50 flex items-center justify-center bg-black/85 backdrop-blur-sm p-4"
          >
            {/* Split Screen Modal */}
            <motion.div
               initial={{ scale: 0.8, opacity: 0 }}
               animate={{ scale: 1, opacity: 1 }}
               exit={{ scale: 0.8, opacity: 0 }}
               transition={{ duration: 0.3, ease: [0.34, 1.56, 0.64, 1] }}
               onClick={(e) => e.stopPropagation()}
               className="w-full max-w-[900px] h-[88vh] bg-white rounded-[16px] overflow-hidden flex shadow-2xl relative"
            >
               {/* Left Panel (Media & Caption) - 55% */}
               <div className="w-[55%] h-full bg-black relative flex-shrink-0">
                  <motion.img 
                    key={filteredReels[overlayReelIndex].id}
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                    transition={{ duration: 0.2 }}
                    src={filteredReels[overlayReelIndex].image} 
                    alt={filteredReels[overlayReelIndex].title} 
                    className="w-full h-full object-cover" 
                  />

                  {/* Bottom Image Overlay */}
                  <div className="absolute inset-x-0 bottom-0 p-[20px] pt-[40px] z-10 flex flex-col justify-end" style={{ background: 'linear-gradient(to top, rgba(0,0,0,0.9) 0%, transparent 100%)' }}>
                    <div className="mb-3">
                      <p className="text-white text-[13px] leading-[1.5] line-clamp-3">
                        {filteredReels[overlayReelIndex].title} and more amazing moments from the recent event! Don't miss out on what we have planned next.
                      </p>
                      <span className="text-[#A78BFA] text-[13px] font-medium block mt-1">
                        #{filteredReels[overlayReelIndex].category.toLowerCase()} #college #events
                      </span>
                    </div>

                    <div className="flex flex-row items-center gap-[10px]">
                      <img 
                        src={filteredReels[overlayReelIndex].avatar} 
                        alt="Creator" 
                        className="w-[32px] h-[32px] rounded-full border border-white/20 object-cover"
                      />
                      <div className="flex items-center gap-1.5">
                        <span className="text-white font-bold text-[14px] leading-none">{filteredReels[overlayReelIndex].posterName}</span>
                        <span className="text-white/60 font-medium text-[12px] leading-none mt-[1px]">· {filteredReels[overlayReelIndex].org}</span>
                      </div>
                    </div>
                  </div>
               </div>

               {/* Right Panel (Details & Comments) - 45% */}
               <div className="w-[45%] h-full bg-white flex flex-col relative">
                  
                  {/* Top Nav (Close + Arrows) */}
                  <div className="sticky top-0 bg-white z-20 flex items-center justify-end px-4 py-3 gap-2">
                    <button 
                      onClick={(e) => { e.stopPropagation(); if(overlayReelIndex > 0) setOverlayReelIndex(prev => prev - 1); }}
                      disabled={overlayReelIndex === 0}
                      className="w-[32px] h-[32px] rounded-full border border-slate-200 flex items-center justify-center text-slate-400 hover:text-slate-600 hover:bg-slate-50 transition-colors disabled:opacity-30"
                    >
                      <ArrowLeft className="w-4 h-4" />
                    </button>
                    <button 
                      onClick={(e) => { e.stopPropagation(); if(overlayReelIndex < filteredReels.length - 1) setOverlayReelIndex(prev => prev + 1); }}
                      disabled={overlayReelIndex === filteredReels.length - 1}
                      className="w-[32px] h-[32px] rounded-full border border-slate-200 flex items-center justify-center text-slate-400 hover:text-slate-600 hover:bg-slate-50 transition-colors disabled:opacity-30"
                    >
                      <ArrowRight className="w-4 h-4" />
                    </button>
                    <div className="w-px h-[20px] bg-slate-200 mx-1" />
                    <button 
                      onClick={() => setOverlayReelIndex(null)}
                      className="w-[32px] h-[32px] flex items-center justify-center text-slate-400 hover:text-slate-900 transition-colors"
                    >
                      <X className="w-6 h-6" />
                    </button>
                  </div>

                  {/* Scrollable Content Container */}
                  <div className="flex-1 overflow-y-auto no-scrollbar px-[20px] pb-[20px]">
                    
                    {/* Section A: Event Details */}
                    <div>
                      <h2 className="font-bold text-[18px] text-[#0F0F1A] mt-[4px] leading-tight">
                        {filteredReels[overlayReelIndex].title}
                      </h2>
                      
                      <div className="flex items-center justify-between mt-[16px]">
                        <div className="flex items-center gap-[10px]">
                          <img 
                            src={filteredReels[overlayReelIndex].avatar} 
                            alt={filteredReels[overlayReelIndex].posterName} 
                            className="w-[36px] h-[36px] rounded-full border border-slate-100 object-cover"
                          />
                          <div className="flex flex-col">
                            <span className="text-[#0F0F1A] font-bold text-[13px] leading-tight">{filteredReels[overlayReelIndex].posterName}</span>
                            <span className="text-slate-500 font-medium text-[11px] leading-tight">{filteredReels[overlayReelIndex].org}</span>
                          </div>
                        </div>
                        <button className="px-3 py-1 rounded-full border border-[#7C3AED] text-[#7C3AED] text-[12px] font-bold hover:bg-slate-50 transition-colors">
                          Follow
                        </button>
                      </div>

                      <div className="h-px w-full bg-slate-100 my-[16px]" />

                      {/* 2x2 Details Grid */}
                      <div className="grid grid-cols-2 gap-y-[12px] gap-x-[16px]">
                        <div className="flex items-start gap-2">
                          <Calendar className="w-[16px] h-[16px] text-slate-400 shrink-0 mt-0.5" />
                          <div className="flex flex-col">
                            <span className="text-[10px] text-slate-400 font-bold uppercase tracking-wider">Date</span>
                            <span className="text-[13px] text-slate-700 font-medium">Apr 18, 2026</span>
                          </div>
                        </div>
                        <div className="flex items-start gap-2">
                          <MapPin className="w-[16px] h-[16px] text-slate-400 shrink-0 mt-0.5" />
                          <div className="flex flex-col">
                            <span className="text-[10px] text-slate-400 font-bold uppercase tracking-wider">Venue</span>
                            <span className="text-[13px] text-slate-700 font-medium">{filteredReels[overlayReelIndex].org}, Mumbai</span>
                          </div>
                        </div>
                        <div className="flex items-start gap-2">
                          <LayoutGrid className="w-[16px] h-[16px] text-slate-400 shrink-0 mt-0.5" />
                          <div className="flex flex-col items-start">
                            <span className="text-[10px] text-slate-400 font-bold uppercase tracking-wider">Category</span>
                            <span className="text-[10px] bg-[#F3E8FF] text-[#7C3AED] font-bold px-2 py-0.5 rounded mt-0.5">{filteredReels[overlayReelIndex].category}</span>
                          </div>
                        </div>
                        <div className="flex items-start gap-2">
                          <Users className="w-[16px] h-[16px] text-slate-400 shrink-0 mt-0.5" />
                          <div className="flex flex-col">
                            <span className="text-[10px] text-slate-400 font-bold uppercase tracking-wider">Registered</span>
                            <span className="text-[13px] text-slate-700 font-medium">1,200 registered</span>
                          </div>
                        </div>
                      </div>

                      <div className="h-px w-full bg-slate-100 my-[16px]" />

                      <button className="w-full bg-gradient-to-r from-[#7C3AED] to-[#6D28D9] text-white font-bold rounded-[10px] py-[12px] text-[14px] shadow-md hover:shadow-lg transition-all active:scale-[0.98]">
                        Visit Event Page →
                      </button>
                    </div>

                    {/* Section B: Actions Row */}
                    <div className="flex items-center justify-between px-4 mt-[24px] text-slate-500">
                      <button className="flex items-center gap-1.5 hover:text-[#7C3AED] transition-colors group">
                        <Heart className="w-6 h-6 group-hover:fill-[#7C3AED] group-hover:text-[#7C3AED]" />
                        <span className="text-[13px] font-bold">2.4k</span>
                      </button>
                      <button className="flex items-center gap-1.5 hover:text-[#7C3AED] transition-colors group">
                        <MessageCircle className="w-[22px] h-[22px] group-hover:fill-[#7C3AED] group-hover:text-[#7C3AED]" />
                        <span className="text-[13px] font-bold">48</span>
                      </button>
                      <button className="flex items-center gap-1.5 hover:text-[#7C3AED] transition-colors">
                        <Bookmark className="w-[22px] h-[22px]" />
                        <span className="text-[13px] font-bold">Save</span>
                      </button>
                      <button className="flex items-center gap-1.5 hover:text-[#7C3AED] transition-colors">
                        <Share2 className="w-[22px] h-[22px]" />
                      </button>
                    </div>

                    <div className="h-px w-full bg-slate-100 my-[20px]" />

                    {/* Section C: Comments */}
                    <div>
                      <h3 className="font-bold text-[14px] text-[#0F0F1A] mb-[16px]">Comments (48)</h3>
                      
                      {/* Input Row */}
                      <div className="flex items-center gap-[12px] mb-[24px]">
                        <img 
                          src="https://images.unsplash.com/photo-1535713875002-d1d0cf377fde?w=100&h=100&fit=crop&crop=face" 
                          alt="You" 
                          className="w-[32px] h-[32px] rounded-full object-cover border border-slate-200"
                        />
                        <input 
                          type="text" 
                          placeholder="Add a comment..." 
                          className="flex-1 bg-slate-50 border border-slate-200 rounded-full px-[14px] py-[8px] text-[13px] outline-none focus:border-[#7C3AED] focus:ring-1 focus:ring-[#7C3AED] transition-all"
                        />
                        <button className="text-[#7C3AED] font-bold text-[13px] hover:text-[#6D28D9]">Post</button>
                      </div>

                      {/* Mock Comments List */}
                      <div className="space-y-[16px]">
                        {[
                          { name: "Ananya Roy", text: "This looks absolutely amazing, definitely registering!", time: "2h", likes: 12, img: "https://images.unsplash.com/photo-1494790108377-be9c29b29330?w=100&h=100&fit=crop&crop=face" },
                          { name: "Kabir Singh", text: "IIT Bombay always goes all out 🔥", time: "3h", likes: 8, img: "https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=100&h=100&fit=crop&crop=face" },
                          { name: "Rohan Verma", text: "Went last year, best experience of my college life", time: "5h", likes: 24, img: "https://images.unsplash.com/photo-1500648767791-00dcc994a43e?w=100&h=100&fit=crop&crop=face" },
                          { name: "Priya Mehta", text: "Is there an online participation option?", time: "6h", likes: 3, img: "https://images.unsplash.com/photo-1438761681033-6461ffad8d80?w=100&h=100&fit=crop&crop=face" },
                          { name: "Dev Sharma", text: "Our team is already registered, see you there!", time: "8h", likes: 17, img: "https://images.unsplash.com/photo-1506794778202-cad84cf45f1d?w=100&h=100&fit=crop&crop=face" },
                          { name: "Meera Nair", text: "The prize pool this year is insane 👀", time: "1d", likes: 31, img: "https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=100&h=100&fit=crop&crop=face" },
                        ].map((comment, i) => (
                          <div key={i} className="flex gap-[12px]">
                            <img src={comment.img} alt={comment.name} className="w-[32px] h-[32px] rounded-full object-cover shrink-0 border border-slate-100" />
                            <div className="flex-1">
                              <div className="flex items-baseline gap-[8px]">
                                <span className="font-bold text-[13px] text-[#0F0F1A]">{comment.name}</span>
                                <span className="text-[11px] text-slate-400 font-medium">{comment.time}</span>
                              </div>
                              <p className="text-[13px] text-slate-700 leading-snug mt-[2px]">{comment.text}</p>
                            </div>
                            <div className="flex flex-col items-center gap-[2px] pt-[2px] pl-2 shrink-0">
                              <Heart className="w-[12px] h-[12px] text-slate-400 hover:text-[#EF4444] hover:fill-[#EF4444] cursor-pointer transition-colors" />
                              <span className="text-[10px] text-slate-400 font-bold">{comment.likes}</span>
                            </div>
                          </div>
                        ))}
                      </div>
                    </div>
                    
                  </div>
               </div>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
};

/* ────────────────────────────────────────────────────────
   COMPONENTS: CATEGORIES PAGE
   ──────────────────────────────────────────────────────── */

const CategoriesPage = () => {
  const QUICK_CHIPS = [
    { label: "Closing Soon", active: true },
    { label: "Free Entry", active: false },
    { label: "Workshops", active: false },
    { label: "Hackathons", active: false },
  ];

  const CATEGORY_CARDS = [
    { id: 1, name: "Tech & Innovation", events: 12, height: "220px", width: "calc(60% - 6px)", image: "https://images.unsplash.com/photo-1504384308090-c894fdcc538d?w=800&auto=format&fit=crop" },
    { id: 2, name: "Cultural", events: 8, height: "220px", width: "calc(40% - 6px)", image: "https://images.unsplash.com/photo-1492684223066-81342ee5ff30?w=800&auto=format&fit=crop" },
    { id: 3, name: "Sports", events: 6, height: "180px", width: "calc(33.333% - 8px)", image: "https://images.unsplash.com/photo-1546519638-68e109498ffc?w=600&auto=format&fit=crop" },
    { id: 4, name: "Arts & Design", events: 9, height: "180px", width: "calc(33.333% - 8px)", image: "https://images.unsplash.com/photo-1531482615713-2afd69097998?w=600&auto=format&fit=crop" },
    { id: 5, name: "Entrepreneurship", events: 7, height: "180px", width: "calc(33.333% - 8px)", image: "https://images.unsplash.com/photo-1540575467063-178a50c2df87?w=600&auto=format&fit=crop" },
    { id: 6, name: "Networking", events: 5, height: "160px", width: "calc(50% - 6px)", image: "https://images.unsplash.com/photo-1511578314322-379afb476865?w=800&auto=format&fit=crop" },
    { id: 7, name: "Wellness", events: 3, height: "160px", width: "calc(50% - 6px)", image: "https://images.unsplash.com/photo-1506126613408-eca07ce68773?w=800&auto=format&fit=crop" }
  ];

  return (
    <div className="w-full pb-[40px]">
      
      {/* 🔍 SECTION 1 — Search Bar */}
      <div className="relative w-full h-[44px] mb-[20px] group">
        <div className="absolute inset-y-0 left-0 pl-[16px] flex items-center pointer-events-none">
          <Search className="w-[18px] h-[18px] text-slate-400 group-focus-within:text-[#7C3AED] transition-colors" />
        </div>
        <input 
          type="text" 
          placeholder="Find your next obsession..." 
          className="w-full h-full pl-[44px] pr-[16px] rounded-full border border-[#E5E7EB] bg-white text-[14px] text-[#0F0F1A] placeholder:text-slate-400 outline-none focus:border-[#7C3AED] focus:ring-[3px] focus:ring-[#7C3AED]/10 transition-all shadow-sm"
        />
      </div>

      {/* 🏷 SECTION 2 — Quick Filter Chips */}
      <div className="flex items-center flex-wrap gap-[8px] mb-[28px]">
        {QUICK_CHIPS.map((chip, idx) => (
          <button 
            key={idx}
            className={`rounded-full px-[14px] py-[6px] text-[12px] font-bold transition-all shadow-sm
              ${chip.active 
                ? 'bg-[#7C3AED] text-white border border-[#7C3AED]' 
                : 'bg-white text-slate-500 border border-[#E5E7EB] hover:bg-slate-50 hover:text-slate-900'
              }`}
          >
            {chip.label}
          </button>
        ))}
      </div>

      {/* 🗂 SECTION 3 — Browse by Interest (Masonry Grid) */}
      <div>
        <div className="flex items-center justify-between mb-[16px]">
          <h2 className="font-bold text-[18px] text-[#0F0F1A]">Browse by Interest</h2>
          <button className="text-[#7C3AED] text-[12px] font-bold uppercase tracking-[0.05em] hover:underline">
            View All
          </button>
        </div>

        <div className="flex flex-wrap gap-[12px]">
          {CATEGORY_CARDS.map((card, index) => (
            <motion.div
              key={card.id}
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true, margin: "0px 0px -50px 0px" }}
              transition={{ duration: 0.4, delay: index * 0.08, ease: "easeOut" }}
              onClick={() => window.location.href = `/explore?category=${encodeURIComponent(card.name)}`}
              className="relative rounded-[16px] overflow-hidden cursor-pointer group shadow-sm bg-slate-100"
              style={{ width: card.width, height: card.height }}
            >
              {/* Inner scalable image wrapper */}
              <div className="absolute inset-0 w-full h-full overflow-hidden rounded-[16px]">
                  <img 
                    src={card.image} 
                    alt={card.name} 
                    className="w-full h-full object-cover transition-transform duration-400 ease-out group-hover:scale-[1.06]"
                    style={{ transitionDuration: '0.4s' }}
                  />
              </div>
              
              {/* Dark Gradient Overlay */}
              <div 
                className="absolute inset-0 transition-opacity duration-300 group-hover:opacity-100 opacity-90"
                style={{ background: 'linear-gradient(to top, rgba(0,0,0,0.65) 0%, transparent 60%)' }}
              />
              
              {/* Content Label */}
              <div className="absolute bottom-[20px] left-[20px] flex flex-col transform transition-transform duration-300 ease-out group-hover:-translate-y-[4px]">
                <h3 className="text-white font-bold text-[16px] leading-tight drop-shadow-md">{card.name}</h3>
                <span className="text-white/80 font-medium text-[12px] mt-[4px] drop-shadow-sm">{card.events} Active Events</span>
              </div>
            </motion.div>
          ))}
        </div>
      </div>

    </div>
  );
};

/* ────────────────────────────────────────────────────────
   COMPONENTS: MY EVENTS PAGE
   ──────────────────────────────────────────────────────── */

const MyEventsPage = () => {
  const [activeTab, setActiveTab] = useState('Registered');
  const tabs = ['Registered', 'Saved', 'Past'];

  return (
    <div className="space-y-8 pb-20 px-4">
      <div className="flex items-center justify-between">
        <h2 className="text-sm font-black text-slate-900 uppercase tracking-[0.2em] flex items-center gap-2">
           <LayoutGrid className="w-4 h-4 text-primary" /> My Portfolio
        </h2>
        <div className="flex items-center gap-2 p-1 bg-slate-50 rounded-2xl border border-slate-100">
          {tabs.map(tab => (
            <button
              key={tab}
              onClick={() => setActiveTab(tab)}
              className={`px-6 py-2 rounded-xl text-[10px] font-black uppercase tracking-widest transition-all
                ${activeTab === tab ? 'bg-gray-900 text-white shadow-md' : 'text-slate-400 hover:text-slate-900'}`}
            >
              {tab}
            </button>
          ))}
        </div>
      </div>

      <div className="space-y-4">
        {MOCK_DATA.events.slice(0, 2).map((event, i) => (
          <BentoCard key={i} className="p-5 flex items-center gap-6 border-slate-100 hover:border-primary/20">
            <div className="w-24 h-24 rounded-2xl overflow-hidden flex-shrink-0 border border-slate-100 shadow-sm">
              <img src={event.image} className="w-full h-full object-cover" alt="Event" />
            </div>
            <div className="flex-1">
              <div className="flex items-center gap-2 mb-2">
                <span className="px-2 py-0.5 rounded-md bg-[#E8DFF5] text-primary text-[9px] font-black uppercase tracking-widest">Confirmed</span>
                <span className="text-[10px] text-slate-400 font-bold uppercase tracking-tight">Starts in 4d 12h</span>
              </div>
              <h3 className="text-xl font-bold text-slate-900 tracking-tight">{event.title}</h3>
              <p className="text-[13px] text-slate-500 font-bold mt-1">{event.organizer} · {event.college}</p>
            </div>
            <div className="flex gap-3">
              <RippleButton variant="secondary" className="p-4 rounded-xl border-none">
                 <Search className="w-5 h-5 text-primary" />
              </RippleButton>
              <RippleButton className="px-8 py-4 rounded-xl flex items-center gap-2 shadow-lg shadow-gray-100">
                <span className="text-[11px] font-black uppercase tracking-widest text-white">View Pass</span>
              </RippleButton>
            </div>
          </BentoCard>
        ))}
      </div>

      {/* Mini Calendar - Clean UI */}
      <BentoCard className="p-8 border-slate-100 bg-slate-50/30">
        <div className="flex items-center justify-between mb-8">
          <h3 className="text-sm font-black uppercase tracking-[0.2em] text-slate-900 flex items-center gap-3">
            <Calendar className="w-5 h-5 text-primary" /> ACADEMIC TIMELINE
          </h3>
          <button className="text-[10px] font-black uppercase text-primary tracking-widest hover:underline decoration-2 underline-offset-4">Full Schedule</button>
        </div>
        <div className="grid grid-cols-7 gap-3">
          {Array.from({length: 31}).map((_, i) => (
            <div 
              key={i} 
              className={`aspect-square rounded-xl flex items-center justify-center text-[10px] font-black border transition-all
                ${[18, 20, 22].includes(i+1) ? 'bg-primary text-white border-primary shadow-lg shadow-primary/20 scale-110' : 'bg-white text-slate-400 border-slate-100 shadow-sm hover:border-primary/20'}`}
            >
              {i + 1}
            </div>
          ))}
        </div>
      </BentoCard>
    </div>
  );
};

/* ────────────────────────────────────────────────────────
   COMPONENTS: RIGHT PANEL
   ──────────────────────────────────────────────────────── */

const TrendingCarousel = () => {
  const [currentIndex, setCurrentIndex] = useState(0);
  
  const slides = [
    {
      title: "Smart India Hackathon",
      org: "Govt. of India · Pan India",
      count: "12.4k",
      category: "Hackathon",
      catBg: "bg-[#F3F0FF] text-[#7C3AED]",
      img: "https://images.unsplash.com/photo-1504384308090-c894fdcc538d?w=600&auto=format&fit=crop"
    },
    {
      title: "Mood Indigo 2026",
      org: "IIT Bombay · Mumbai",
      count: "8.2k",
      category: "Cultural",
      catBg: "bg-[#FFF0F6] text-pink-600",
      img: "https://images.unsplash.com/photo-1492684223066-81342ee5ff30?w=600&auto=format&fit=crop"
    },
    {
      title: "UI/UX Bootcamp",
      org: "BITS Pilani · Pilani",
      count: "890",
      category: "Workshop",
      catBg: "bg-[#F0FAFA] text-teal-600",
      img: "https://images.unsplash.com/photo-1531482615713-2afd69097998?w=600&auto=format&fit=crop"
    },
    {
      title: "Startup Summit",
      org: "IIT Delhi · Delhi",
      count: "3.1k",
      category: "Competition",
      catBg: "bg-[#EFF6FF] text-blue-600",
      img: "https://images.unsplash.com/photo-1540575467063-178a50c2df87?w=600&auto=format&fit=crop"
    }
  ];

  useEffect(() => {
    const timer = setInterval(() => {
      setCurrentIndex(prev => (prev + 1) % slides.length);
    }, 3000);
    return () => clearInterval(timer);
  }, [slides.length]);

  return (
    <div className="w-full flex flex-col gap-2">
      <div className="relative w-full rounded-[12px] overflow-hidden bg-slate-50 isolate">
        <div 
          className="flex flex-nowrap w-full"
          style={{ transform: `translateX(-${currentIndex * 100}%)`, transition: "transform 0.5s ease" }}
        >
          {slides.map((s, i) => (
            <div key={i} className="w-full flex-shrink-0 flex flex-col">
              <div className="relative w-full h-[110px] rounded-[12px] overflow-hidden">
                <img src={s.img} alt={s.title} className="w-full h-full object-cover" />
                <div className="absolute inset-0 bg-gradient-to-t from-gray-900/90 via-gray-900/20 to-transparent" />
                
                {/* Top Right Chip */}
                <div className="absolute top-2 right-2 px-2 py-1 rounded-full bg-black/40 backdrop-blur-sm shadow flex items-center gap-1 leading-none">
                  <span className="text-[10px]">🔥</span>
                  <span className="text-[10px] font-bold text-white tracking-wide">{s.count}</span>
                </div>

                {/* Bottom Left Info */}
                <div className="absolute bottom-2 left-3 flex flex-col">
                  <h4 className="text-[13px] font-bold text-white leading-tight shadow-sm">{s.title}</h4>
                  <p className="text-[11px] text-white/80 font-medium leading-tight mt-0.5">{s.org}</p>
                </div>
              </div>
              
              {/* Below Image */}
              <div className="flex items-center gap-2 mt-2 px-1">
                <span className={`px-2 py-0.5 rounded-full text-[10px] font-bold ${s.catBg}`}>
                  {s.category}
                </span>
                <span className="text-[10px] font-bold text-[#7C3AED] hover:underline cursor-pointer tracking-tight">Register →</span>
              </div>
            </div>
          ))}
        </div>
      </div>
      
      {/* Dot Indicators */}
      <div className="flex items-center justify-center gap-1 mt-1">
        {slides.map((_, i) => (
          <button 
            key={i}
            onClick={() => setCurrentIndex(i)}
            className={`w-2 h-2 rounded-full transition-colors ${i === currentIndex ? 'bg-[#7C3AED]' : 'bg-slate-200'}`}
          />
        ))}
      </div>
    </div>
  );
};

const CountdownTimer = ({ initialDays, initialHours, initialMinutes }) => {
  const [timeLeft, setTimeLeft] = useState(() => {
    // Convert to total seconds
    return (initialDays * 24 * 60 + initialHours * 60 + initialMinutes) * 60;
  });

  useEffect(() => {
    const timer = setInterval(() => {
      setTimeLeft(prev => (prev > 0 ? prev - 1 : 0));
    }, 1000);
    return () => clearInterval(timer);
  }, []);

  const d = Math.floor(timeLeft / (24 * 3600));
  const h = Math.floor((timeLeft % (24 * 3600)) / 3600);
  const m = Math.floor((timeLeft % 3600) / 60);
  const s = timeLeft % 60;

  return (
    <span className="text-[#EF4444] font-bold text-[12px]">
      closes in {d}d {h}h {m}m {s}s
    </span>
  );
};

const RightPanel = () => {
  const CardContainer = ({ children, className = "", delay = 0 }) => (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4, delay }}
      whileHover={{ y: -2, boxShadow: '0 12px 24px -8px rgba(0,0,0,0.15)' }}
      className={`bg-white rounded-[16px] shadow-[0_2px_12px_rgba(0,0,0,0.04)] p-4 transition-all ${className}`}
    >
      {children}
    </motion.div>
  );

  const SectionHeader = ({ icon, text, extra }) => (
    <div className="flex items-center gap-2 mb-4">
      {icon && <div className="w-5 flex items-center justify-center font-normal">{icon}</div>}
      <div className="text-[11px] uppercase tracking-[0.08em] font-bold text-slate-500">
        {text}
      </div>
      {extra && <div className="ml-auto">{extra}</div>}
    </div>
  );

  return (
    <div className="flex flex-col gap-[14px] bg-[#F8F7FF] p-4 rounded-3xl min-h-full overflow-y-auto no-scrollbar">
      
      {/* CARD 1 - Bennett University Events */}
      <CardContainer delay={0}>
        <SectionHeader icon="🏫" text="BENNETT UNIVERSITY" />
        
        {/* Calendar Strip */}
        <div className="flex justify-between w-full mb-6">
          {[
            { day: 'Mon', date: '15' },
            { day: 'Tue', date: '16' },
            { day: 'Wed', date: '17' },
            { day: 'Thu', date: '18' },
            { day: 'Fri', date: '19' },
            { day: 'Sat', date: '20', hasEvent: true, today: true },
            { day: 'Sun', date: '21' },
          ].map((d, i) => (
            <div key={i} className="flex flex-col items-center gap-1.5 min-w-[28px]">
              <span className="text-[10px] text-slate-400 font-medium">{d.day}</span>
              <div className={`w-7 h-7 rounded-full flex items-center justify-center text-[11px] font-bold ${d.today ? 'bg-[#7C3AED] text-white' : 'text-slate-700'}`}>
                {d.date}
              </div>
              {d.hasEvent && <div className="w-1.5 h-1.5 rounded-full bg-[#7C3AED]" />}
            </div>
          ))}
        </div>

        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <div className="flex items-start gap-3">
              <div className="w-2.5 h-2.5 rounded-full bg-[#7C3AED] mt-1.5 flex-shrink-0" />
              <div className="flex flex-col">
                <h4 className="font-bold text-slate-900 text-[13px] leading-tight">Bennett Hackathon 3.0</h4>
                <p className="text-[10px] text-slate-500 font-medium mt-0.5">Tech Club</p>
                <button className="text-[10px] font-bold text-[#7C3AED] text-left mt-1 hover:underline">Register →</button>
              </div>
            </div>
            <div className="px-2.5 py-1 rounded-md bg-slate-100 text-[10px] font-bold text-slate-500 flex-shrink-0">
              Apr 20
            </div>
          </div>

          <div className="h-px w-full bg-slate-100" />

          <div className="flex items-center justify-between">
            <div className="flex items-start gap-3">
              <div className="w-2.5 h-2.5 rounded-full bg-pink-500 mt-1.5 flex-shrink-0" />
              <div className="flex flex-col">
                <h4 className="font-bold text-slate-900 text-[13px] leading-tight">Spring Fest 2026</h4>
                <p className="text-[10px] text-slate-500 font-medium mt-0.5">Cultural Society</p>
                <button className="text-[10px] font-bold text-[#7C3AED] text-left mt-1 hover:underline">Register →</button>
              </div>
            </div>
            <div className="px-2.5 py-1 rounded-md bg-slate-100 text-[10px] font-bold text-slate-500 flex-shrink-0">
              Apr 25
            </div>
          </div>
        </div>
      </CardContainer>

      {/* CARD 2 - Trending Nationwide */}
      <CardContainer delay={0.1} className="overflow-hidden">
        <SectionHeader icon="🔥" text="TRENDING NATIONWIDE" />
        
        <div className="w-full mb-3">
          <TrendingCarousel />
        </div>

        <div className="h-px w-full bg-slate-100 mb-3" />
        <div className="flex justify-end">
          <button className="text-[12px] font-bold text-[#7C3AED] hover:underline">View All Trending →</button>
        </div>
      </CardContainer>

      {/* CARD 3 - Closing Soon */}
      <CardContainer delay={0.2} className="!bg-[#FFF5F5] border border-[#FED7D7]">
        <SectionHeader 
          icon="⏳" 
          text="CLOSING SOON" 
          extra={<div className="w-2 h-2 rounded-full bg-[#EF4444] animate-pulse" />}
        />
        
        <div className="space-y-4">
          <div className="flex flex-col gap-1.5">
            <h4 className="font-bold text-slate-900 text-[14px] leading-tight">TechKriti '26</h4>
            <p className="text-[12px] text-slate-500">IIT Kanpur</p>
            <CountdownTimer initialDays={1} initialHours={3} initialMinutes={59} />
            
            <div className="mt-2 space-y-1.5">
              <div className="h-1.5 w-full bg-slate-200 rounded-full overflow-hidden">
                <div className="h-full bg-[#EF4444] rounded-full" style={{ width: '68%' }} />
              </div>
              <div className="flex justify-between items-center px-1">
                <span className="text-[10px] text-slate-500 font-medium">340/500 seats filled</span>
                <button className="text-[11px] font-bold text-[#EF4444] hover:underline">Register Now →</button>
              </div>
            </div>
          </div>
          
          <div className="h-px w-full bg-[#FED7D7]" />
          
          <div className="flex flex-col gap-1.5">
            <h4 className="font-bold text-slate-900 text-[14px] leading-tight">UI/UX Bootcamp</h4>
            <p className="text-[12px] text-slate-500">BITS Pilani</p>
            <CountdownTimer initialDays={2} initialHours={11} initialMinutes={0} />
            
            <div className="mt-2 space-y-1.5">
              <div className="h-1.5 w-full bg-slate-200 rounded-full overflow-hidden">
                <div className="h-full bg-[#EF4444] rounded-full" style={{ width: '89%' }} />
              </div>
              <div className="flex justify-between items-center px-1">
                <span className="text-[10px] text-slate-500 font-medium">89/100 seats filled</span>
                <button className="text-[11px] font-bold text-[#EF4444] hover:underline">Register Now →</button>
              </div>
            </div>
          </div>
        </div>
      </CardContainer>

      {/* CARD 4 - Suggested Accounts */}
      <CardContainer delay={0.3}>
        <SectionHeader icon="👥" text="PEOPLE TO FOLLOW" />
        
        <div className="space-y-4">
          {[
            {
              name: "Ananya Roy",
              handle: "@ananya_dev",
              tag: "IIT Bombay",
              img: "https://images.unsplash.com/photo-1494790108377-be9c29b29330?w=100&h=100&fit=crop&crop=face"
            },
            {
              name: "Kabir Singh",
              handle: "@kabir_iitd",
              tag: "IIT Delhi",
              img: "https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=100&h=100&fit=crop&crop=face"
            },
            {
              name: "Priya Mehta",
              handle: "@priya_ux",
              tag: "BITS Pilani",
              img: "https://images.unsplash.com/photo-1438761681033-6461ffad8d80?w=100&h=100&fit=crop&crop=face"
            }
          ].map((person, i) => (
            <div key={i}>
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-full overflow-hidden flex-shrink-0 bg-slate-100 shadow-sm border border-slate-200">
                  <img src={person.img} className="w-full h-full object-cover" alt={person.name} />
                </div>
                <div className="flex-1 min-w-0">
                  <h4 className="text-[13px] font-bold text-slate-900 truncate tracking-tight leading-tight">{person.name}</h4>
                  <div className="flex items-center gap-1.5 mt-0.5">
                    <span className="text-[10px] text-slate-500 font-medium truncate">{person.handle}</span>
                    <span className="px-1.5 py-0.5 rounded-full bg-[#F3F0FF] text-[#7C3AED] border border-purple-100 text-[8px] font-black uppercase tracking-widest whitespace-nowrap">
                      {person.tag}
                    </span>
                  </div>
                </div>
                <button className="px-3 py-1 rounded-full border border-[#7C3AED] text-[#7C3AED] text-[10px] font-bold uppercase tracking-widest hover:bg-[#7C3AED] hover:text-white transition-colors whitespace-nowrap">
                  Follow
                </button>
              </div>
              {i < 2 && <div className="h-px w-full bg-slate-50 mt-4" />}
            </div>
          ))}
        </div>
      </CardContainer>
    </div>
  );
};

/* ────────────────────────────────────────────────────────
   MAIN PAGE SHELL
   ──────────────────────────────────────────────────────── */

export const DashboardV2 = () => {
  const [activeTab, setActiveTab] = useState('feed');

  const renderPage = () => {
    switch(activeTab) {
      case 'feed': return <FeedPage />;
      case 'explore': return <ExplorePage />;
      case 'reels': return <ReelsPage />;
      case 'categories': return <CategoriesPage />;
      case 'my-events': return <MyEventsPage />;
      default: return <FeedPage />;
    }
  };

  return (
    <div className="min-h-screen bg-white text-slate-900 font-sans selection:bg-primary/20 selection:text-primary relative overflow-hidden">
      {/* Visual background layers */}
      <ParticleBackground />

      <style dangerouslySetInnerHTML={{ __html: `
        @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;400;500;600;700&family=Inter:wght@400;500;600;700;800;900&display=swap');
        :root { font-family: 'Inter', sans-serif; }
        .font-display { font-family: 'Space Grotesk', sans-serif; }
        .no-scrollbar::-webkit-scrollbar { display: none; }
        .no-scrollbar { -ms-overflow-style: none; scrollbar-width: none; }
        
        @keyframes ring-pulse {
          0% { box-shadow: 0 0 0 0 rgba(124, 58, 237, 0.2); }
          70% { box-shadow: 0 0 0 10px rgba(124, 58, 237, 0); }
          100% { box-shadow: 0 0 0 0 rgba(124, 58, 237, 0); }
        }
        .active-pulse {
          animation: ring-pulse 2s infinite;
        }
      `}} />

      <main className="relative z-10 max-w-[1536px] mx-auto h-screen flex gap-6 p-6">
        {/* Left Sidebar */}
        <div className="hidden lg:block w-[280px] flex-shrink-0 h-full">
          <Sidebar activeTab={activeTab} setActiveTab={setActiveTab} />
        </div>

        {/* Center Panel (Page Renderer) */}
        <div className="flex-1 h-full overflow-y-auto no-scrollbar rounded-[2rem] bg-slate-50/50 border border-slate-100/50 shadow-inner">
          <AnimatePresence mode="wait">
            <motion.div
              key={activeTab}
              initial={{ opacity: 0, y: 15 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -15 }}
              transition={SPRING}
              className="min-h-full p-6"
            >
              {renderPage()}
            </motion.div>
          </AnimatePresence>
        </div>

        {/* Right Panel */}
        {activeTab !== 'reels' && (
          <div className="hidden xl:block w-[340px] flex-shrink-0 h-full overflow-y-auto no-scrollbar">
             <RightPanel />
          </div>
        )}
      </main>
    </div>
  );
};

export default DashboardV2;
