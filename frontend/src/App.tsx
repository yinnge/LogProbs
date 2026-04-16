import { Routes, Route } from 'react-router-dom'
import Layout from './components/Layout'
import FingerprintList from './pages/FingerprintList'
import VerifyFingerprint from './pages/VerifyFingerprint'
import AddFingerprint from './pages/AddFingerprint'
import PricingManagement from './pages/PricingManagement'

function App() {
  return (
    <Layout>
      <Routes>
        <Route path="/" element={<FingerprintList />} />
        <Route path="/verify/:fingerprintId" element={<VerifyFingerprint />} />
        <Route path="/add" element={<AddFingerprint />} />
        <Route path="/pricing" element={<PricingManagement />} />
      </Routes>
    </Layout>
  )
}

export default App
