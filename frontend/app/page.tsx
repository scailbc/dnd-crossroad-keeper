import Link from 'next/link';

export default function Home() {
  return (
    <div style={{ padding: '2rem' }}>
      <h1>D&D Crossroad Keeper</h1>
      <p>Welcome to the ultimate D&D campaign management system</p>
      
      <div style={{ marginTop: '2rem' }}>
        <Link href="/login" style={{ marginRight: '1rem' }}>
          <button>Login</button>
        </Link>
        <Link href="/campaigns" style={{ marginRight: '1rem' }}>
          <button>View Campaigns</button>
        </Link>
        <Link href="/chat">
          <button>Chat with Agents</button>
        </Link>
      </div>
    </div>
  );
}
