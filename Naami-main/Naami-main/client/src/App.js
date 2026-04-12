import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { LandingLayout } from './components/layout/LandingLayout';
import { ShellLayout } from './components/layout/ShellLayout';
import { LandingPage } from './pages/LandingPage';
import { Profile } from './pages/Profile';
import { Login } from './pages/Login';
import { Signup } from './pages/Signup';
import { DashboardV2 } from './pages/DashboardV2';
import { Explore } from './pages/Explore';
import { Events } from './pages/Events';
import { Notifications } from './pages/Notifications';

function App() {
  return (
    <Router>
      <Routes>
        {/* Landing — standalone with top navbar */}
        <Route element={<LandingLayout />}>
          <Route path="/" element={<LandingPage />} />
        </Route>

        {/* Auth routes */}
        <Route path="/login" element={<Login />} />
        <Route path="/signup" element={<Signup />} />

        {/* New Premium Dashboard V2 / Feed — standalone 3-column layout */}
        <Route path="/feed" element={<DashboardV2 />} />
        <Route path="/event/:eventId" element={<DashboardV2 />} />

        {/* App shell — sidebar + bottom bar for utility pages */}
        <Route element={<ShellLayout />}>
          <Route path="/explore" element={<Explore />} />
          <Route path="/events" element={<Events />} />
          <Route path="/notifications" element={<Notifications />} />
          <Route path="/profile" element={<Profile />} />
          <Route path="/:username" element={<Profile />} />
        </Route>
      </Routes>
    </Router>
  );
}

export default App;

