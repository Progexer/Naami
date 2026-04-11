# Frontend — Mobile (React Native + Expo)

Native mobile app for iOS and Android using React Native and Expo.

## Setup

```bash
cd frontend/mobile
npm install
cp .env.example .env
npm start
```

Scan QR code with Expo app on your phone.

## Tech Stack
- **Framework**: React Native + Expo
- **Navigation**: Expo Router
- **Styling**: NativeWind (Tailwind for React Native)
- **State**: Zustand
- **API Client**: Axios
- **Database**: Supabase (via backend)

## Project Structure

```
mobile/
├── app/           # Expo Router navigation screens
├── components/    # Reusable React Native components
├── hooks/         # Custom React hooks
├── lib/          # Utilities (API wrapper, constants)
├── store/        # State management (Zustand)
├── assets/       # Images, fonts, etc
├── app.json      # Expo config
└── package.json
```

## Available Screens

- Home (feed + highlights)
- Explore (discover events)
- Create (post/story creation)
- Inbox (messages)
- Profile (user profile)
- Event detail (event page)
- College detail (college page)
- Chat (messaging)
- Highlights (story viewer)

## API Integration

Same as web — all calls through `lib/api.ts`:

```typescript
import { api } from '@/lib/api';

const posts = await api.get('/feed/posts');
```

## Running on Device

### iOS
```bash
npm run ios
# Or manually open in Xcode
```

### Android
```bash
npm run android
# Or open with Android Studio
```

### Web (Browser - for testing)
```bash
npm run web
```

## Build for Production

### iOS
```bash
eas build --platform ios
```

### Android
```bash
eas build --platform android
```
