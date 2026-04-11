import React from 'react';
import { BadgeCheck, Link as LinkIcon } from 'lucide-react';

export const ProfileHeader = ({ profile }) => {
  if (!profile) return null;

  const {
    name = 'Unknown',
    username = 'unknown',
    isVerified = false,
    avatarUrl,
    stats = { posts: 0, followers: 0, following: 0 },
    bio = '',
    category = '',
    link,
  } = profile;

  const { posts = 0, followers = 0, following = 0 } = stats || {};

  return (
    <div className="p-4 md:p-6 pb-4 border-b border-gray-100">
      {/* Top Bar (Mobile Username) */}
      <div className="flex items-center space-x-1 mb-4 md:hidden">
        <h2 className="text-xl font-bold">{username}</h2>
        {isVerified && <BadgeCheck className="w-5 h-5 text-accent" />}
      </div>

      <div className="flex items-center space-x-6 md:space-x-10 mb-4">
        {/* Avatar */}
        <div className="flex-shrink-0">
          <div className="w-20 h-20 md:w-28 md:h-28 rounded-full bg-gray-200 border border-gray-300 overflow-hidden">
            {avatarUrl ? (
              <img
                src={avatarUrl}
                alt={name}
                className="w-full h-full object-cover"
                onError={(e) => { e.target.style.display = 'none'; }}
              />
            ) : (
              <div className="w-full h-full flex items-center justify-center text-gray-400 text-3xl font-light">
                {name?.charAt(0) || '?'}
              </div>
            )}
          </div>
        </div>

        {/* Stats */}
        <div className="flex flex-1 justify-around md:justify-start md:space-x-8 text-center">
          <div className="flex flex-col items-center">
            <span className="font-bold text-lg md:text-xl">{posts}</span>
            <span className="text-sm text-gray-500 font-medium">Posts</span>
          </div>
          <div className="flex flex-col items-center">
            <span className="font-bold text-lg md:text-xl">{followers}</span>
            <span className="text-sm text-gray-500 font-medium">Followers</span>
          </div>
          <div className="flex flex-col items-center">
            <span className="font-bold text-lg md:text-xl">{following}</span>
            <span className="text-sm text-gray-500 font-medium">Following</span>
          </div>
        </div>
      </div>

      {/* Bio Section */}
      <div className="mb-4">
        <div className="hidden md:flex items-center space-x-1 mb-1">
          <h1 className="font-bold text-base">{name}</h1>
          {isVerified && <BadgeCheck className="w-4 h-4 text-accent mt-0.5" />}
        </div>

        {category && <p className="text-sm text-gray-500 mb-1">{category}</p>}
        {bio && <p className="text-sm whitespace-pre-wrap leading-tight text-textMain max-w-xl">{bio}</p>}
        {link?.url && (
          <a
            href={link.url}
            target="_blank"
            rel="noopener noreferrer"
            className="text-accent text-sm font-medium flex items-center mt-2 hover:underline"
          >
            <LinkIcon className="w-3 h-3 mr-1" />
            {link.label || link.url}
          </a>
        )}
      </div>
    </div>
  );
};
