import React, { useState } from 'react';
import { useParams } from 'react-router-dom';
import { ProfileHeader } from '../components/profile/ProfileHeader';
import { NavTabs } from '../components/profile/NavTabs';
import { BranchHeader } from '../components/shared/BranchHeader';

const MOCK_PROFILE = {
  name: 'Cultural Society',
  username: 'culturalsoc_naami',
  isVerified: true,
  avatarUrl: '',
  category: 'College Club',
  bio: 'The official cultural society. \nOrganizing the biggest fests on campus. 🎉',
  link: { label: 'linktr.ee/culturalsoc', url: '#' },
  stats: { posts: 12, followers: 1450, following: 3 }
};

const MOCK_BREADCRUMBS = [
  { label: 'Naami College', path: '/' },
  { label: 'Cultural Society', path: '/profile' }
];

export const Profile = () => {
  // eslint-disable-next-line no-unused-vars
  const { username } = useParams();
  const [activeTab, setActiveTab] = useState('posts');

  return (
    <div className="flex flex-col min-h-screen">
      <BranchHeader breadcrumbs={MOCK_BREADCRUMBS} />
      <ProfileHeader profile={MOCK_PROFILE} />
      <NavTabs activeTab={activeTab} onTabChange={setActiveTab} />
      
      <div className="flex-1 p-4 bg-gray-50/50">
        {activeTab === 'posts' && (
          <div className="grid grid-cols-3 gap-1 md:gap-2">
            {[1, 2, 3, 4, 5, 6].map((i) => (
              <div key={i} className="aspect-square bg-gray-200"></div>
            ))}
          </div>
        )}
        {activeTab === 'upcoming' && (
           <div className="flex flex-col">
             <div className="text-center p-8 text-gray-500 font-medium tracking-wide text-sm">No upcoming events.</div>
           </div>
        )}
        {activeTab === 'archive' && (
           <div className="flex flex-col opacity-75">
              <div className="text-center p-8 text-gray-500 font-medium tracking-wide text-sm">Archive is empty.</div>
           </div>
        )}
      </div>
    </div>
  );
};
