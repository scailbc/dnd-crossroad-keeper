'use client';

import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import axios, { AxiosError } from 'axios';
import Link from 'next/link';

interface Campaign {
  id: number;
  name: string;
  description: string;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

const API_BASE_URL = process.env.NEXT_PUBLIC_BACKEND_URL;

export default function Campaigns() {
  const [campaigns, setCampaigns] = useState<Campaign[]>([]);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string>('');
  const router = useRouter();

  useEffect(() => {
    const token = localStorage.getItem('token');

    if (!token) {
      router.push('/login');
      return;
    }

    fetchCampaigns(token);
  }, []);

  const fetchCampaigns = async (token: string) => {
    try {
      const response = await axios.get<Campaign[]>(`${API_BASE_URL}/api/campaigns/`, {
        headers: {
          Authorization: `Token ${token}`,
        },
      });
      setCampaigns(response.data);
      setLoading(false);
    } catch (err) {
      const axiosError = err as AxiosError;
      setError(axiosError.message || 'Failed to fetch campaigns');
      setLoading(false);
    }
  };

  const handleLogout = () => {
    localStorage.removeItem('token');
    router.push('/');
  };

  if (loading) return <p>Loading...</p>;

  return (
    <div style={{ padding: '2rem' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <h1>Campaigns</h1>
        <button onClick={handleLogout}>Logout</button>
      </div>

      {error && <p style={{ color: 'red' }}>{error}</p>}

      {campaigns.length === 0 ? (
        <p>No campaigns found</p>
      ) : (
        <div>
          {campaigns.map((campaign: Campaign) => (
            <div
              key={campaign.id}
              style={{
                border: '1px solid #ccc',
                padding: '1rem',
                marginBottom: '1rem',
                borderRadius: '4px',
              }}
            >
              <h2>{campaign.name}</h2>
              <p>{campaign.description}</p>
              <p>
                <strong>Status:</strong> {campaign.is_active ? 'Active' : 'Inactive'}
              </p>
              <p>
                <strong>Created:</strong> {new Date(campaign.created_at).toLocaleDateString()}
              </p>
            </div>
          ))}
        </div>
      )}

      <Link href="/">
        <button style={{ marginTop: '1rem' }}>Back to Home</button>
      </Link>
    </div>
  );
}
