import { BrowserRouter, Routes, Route } from 'react-router-dom'
import { Navbar } from '@/components/Navbar'
import { ProtectedRoute, PublicRoute } from '@/components/ProtectedRoute'
import LandingPage          from '@/pages/LandingPage'
import RegisterPage         from '@/pages/RegisterPage'
import LoginPage            from '@/pages/LoginPage'
import VerifyOTPPage        from '@/pages/VerifyOTPPage'
import DashboardPage        from '@/pages/DashboardPage'
import ProfilePage          from '@/pages/ProfilePage'
import ProfileSetupPage     from '@/pages/ProfileSetupPage'
import PartnerDiscoveryPage from '@/pages/PartnerDiscoveryPage'
import MyConnectionsPage    from '@/pages/MyConnectionsPage'
import GroupDiscoveryPage   from '@/pages/GroupDiscoveryPage'
import GroupDetailPage      from '@/pages/GroupDetailPage'
import EventsPage           from '@/pages/EventsPage'
import EventDetailPage      from '@/pages/EventDetailPage'
import MyEventsPage         from '@/pages/MyEventsPage'
import MarketplacePage      from '@/pages/MarketplacePage'
import ListingDetailPage     from '@/pages/ListingDetailPage'
import MyListingsPage        from '@/pages/MyListingsPage'
import MessagesPage          from '@/pages/MessagesPage'
import NotificationsPage     from '@/pages/NotificationsPage'
import AdminDashboardPage    from '@/pages/AdminDashboardPage'

function App() {
  return (
    <BrowserRouter>
      <Navbar />
      <Routes>
        {/* Public */}
        <Route path="/" element={<LandingPage />} />
        <Route path="/register"   element={<PublicRoute><RegisterPage /></PublicRoute>} />
        <Route path="/login"      element={<PublicRoute><LoginPage /></PublicRoute>} />
        <Route path="/verify-otp" element={<VerifyOTPPage />} />

        {/* Protected */}
        <Route path="/dashboard"    element={<ProtectedRoute><DashboardPage /></ProtectedRoute>} />
        <Route path="/profile"      element={<ProtectedRoute><ProfilePage /></ProtectedRoute>} />
        <Route path="/profile/setup"element={<ProtectedRoute><ProfileSetupPage /></ProtectedRoute>} />

        {/* Phase 3 */}
        <Route path="/partners"     element={<ProtectedRoute><PartnerDiscoveryPage /></ProtectedRoute>} />
        <Route path="/connections"  element={<ProtectedRoute><MyConnectionsPage /></ProtectedRoute>} />

        {/* Phase 4 */}
        <Route path="/groups"       element={<ProtectedRoute><GroupDiscoveryPage /></ProtectedRoute>} />
        <Route path="/groups/:id"   element={<ProtectedRoute><GroupDetailPage /></ProtectedRoute>} />

        {/* Phase 5 */}
        <Route path="/events"       element={<ProtectedRoute><EventsPage /></ProtectedRoute>} />
        <Route path="/events/:id"   element={<ProtectedRoute><EventDetailPage /></ProtectedRoute>} />
        <Route path="/events/my"    element={<ProtectedRoute><MyEventsPage /></ProtectedRoute>} />

        {/* Phase 6 */}
        <Route path="/marketplace"    element={<ProtectedRoute><MarketplacePage /></ProtectedRoute>} />
        <Route path="/marketplace/:id"element={<ProtectedRoute><ListingDetailPage /></ProtectedRoute>} />
        <Route path="/marketplace/my" element={<ProtectedRoute><MyListingsPage /></ProtectedRoute>} />

        {/* Phase 7 */}
        <Route path="/messages"       element={<ProtectedRoute><MessagesPage /></ProtectedRoute>} />

        {/* Phase 8 */}
        <Route path="/notifications"  element={<ProtectedRoute><NotificationsPage /></ProtectedRoute>} />

        {/* Phase 9 */}
        <Route path="/admin"          element={<ProtectedRoute><AdminDashboardPage /></ProtectedRoute>} />

        {/* 404 */}
        <Route path="*" element={
          <div style={{minHeight:'60vh',display:'flex',alignItems:'center',justifyContent:'center',flexDirection:'column',gap:16}}>
            <div style={{fontSize:64}}>🔍</div>
            <h2>Page not found</h2>
            <a href="/" className="btn btn-primary">Go Home</a>
          </div>
        } />
      </Routes>
    </BrowserRouter>
  )
}

export default App
