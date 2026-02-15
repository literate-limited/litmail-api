'use client'

import React, { useEffect, useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import axios from 'axios'

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

export default function Dashboard() {
  const [userId, setUserId] = useState<string | null>(null)

  useEffect(() => {
    const token = localStorage.getItem('token')
    const uid = localStorage.getItem('user_id')
    if (!token) {
      window.location.href = '/login'
      return
    }
    setUserId(uid)
  }, [])

  const { data: dashboard, isLoading } = useQuery({
    queryKey: ['dashboard', userId],
    queryFn: async () => {
      const res = await axios.get(`${API_URL}/api/v1/dashboard/${userId}`)
      return res.data
    },
    enabled: !!userId,
  })

  const { data: domains } = useQuery({
    queryKey: ['domains', userId],
    queryFn: async () => {
      const res = await axios.get(`${API_URL}/api/v1/domains`, {
        params: { user_id: userId }
      })
      return res.data.domains
    },
    enabled: !!userId,
  })

  if (isLoading) return <div className="p-8">Loading...</div>

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow">
        <div className="max-w-7xl mx-auto px-4 py-6 sm:px-6 lg:px-8 flex justify-between items-center">
          <h1 className="text-3xl font-bold text-gray-900">📧 Email Platform</h1>
          <button
            onClick={() => {
              localStorage.clear()
              window.location.href = '/login'
            }}
            className="px-4 py-2 bg-red-600 text-white rounded hover:bg-red-700"
          >
            Logout
          </button>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 py-8 sm:px-6 lg:px-8">
        {/* Stats Grid */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-8">
          <StatCard
            title="Subscription"
            value={dashboard?.subscription_tier}
            icon="💳"
          />
          <StatCard
            title="Domains"
            value={dashboard?.domains?.active || 0}
            subtitle={`of ${dashboard?.domains?.total}`}
            icon="🌐"
          />
          <StatCard
            title="Mailboxes"
            value={dashboard?.mailboxes?.active || 0}
            icon="📬"
          />
          <StatCard
            title="Storage"
            value={`${dashboard?.storage?.used_gb?.toFixed(1) || 0} GB`}
            subtitle={`of ${dashboard?.storage?.quota_gb} GB`}
            icon="💾"
          />
        </div>

        {/* Domains Section */}
        <section className="bg-white rounded-lg shadow mb-8">
          <div className="px-6 py-4 border-b flex justify-between items-center">
            <h2 className="text-xl font-semibold">Domains</h2>
            <button className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700">
              + Add Domain
            </button>
          </div>
          <div className="divide-y">
            {domains && domains.length > 0 ? (
              domains.map((domain: any) => (
                <DomainRow key={domain.id} domain={domain} />
              ))
            ) : (
              <div className="p-6 text-center text-gray-500">
                No domains yet. Add one to get started!
              </div>
            )}
          </div>
        </section>

        {/* Quick Start */}
        <section className="bg-blue-50 border border-blue-200 rounded-lg p-6">
          <h3 className="text-lg font-semibold mb-4">🚀 Quick Start</h3>
          <ol className="space-y-3 text-sm">
            <li>1. <strong>Add a domain</strong> - Use the button above</li>
            <li>2. <strong>Verify DNS records</strong> - Follow the setup wizard</li>
            <li>3. <strong>Create mailboxes</strong> - Add email accounts</li>
            <li>4. <strong>Configure your email client</strong> - Use IMAP/SMTP settings</li>
          </ol>
        </section>
      </main>
    </div>
  )
}

function StatCard({ title, value, subtitle, icon }: any) {
  return (
    <div className="bg-white rounded-lg shadow p-6">
      <div className="flex items-start justify-between">
        <div>
          <p className="text-gray-600 text-sm">{title}</p>
          <p className="text-3xl font-bold text-gray-900 mt-1">{value}</p>
          {subtitle && <p className="text-gray-500 text-xs mt-1">{subtitle}</p>}
        </div>
        <span className="text-3xl">{icon}</span>
      </div>
    </div>
  )
}

function DomainRow({ domain }: any) {
  const statusColor = {
    active: 'bg-green-100 text-green-800',
    pending: 'bg-yellow-100 text-yellow-800',
    verifying: 'bg-blue-100 text-blue-800',
    invalid: 'bg-red-100 text-red-800',
  }

  return (
    <div className="p-6 hover:bg-gray-50 flex items-center justify-between">
      <div>
        <h3 className="font-semibold text-gray-900">{domain.domain_name}</h3>
        <p className="text-sm text-gray-500">{domain.mailbox_count} mailboxes</p>
      </div>
      <div className="flex items-center gap-4">
        <span className={`px-3 py-1 rounded-full text-xs font-semibold ${statusColor[domain.status] || statusColor.pending}`}>
          {domain.status}
        </span>
        <button className="text-blue-600 hover:text-blue-800">Manage</button>
      </div>
    </div>
  )
}
