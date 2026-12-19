import React from 'react';
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import { AuthProvider } from './context/AuthContext';
import { ThemeProvider } from './context/ThemeContext';
import { ToastProvider } from './context/ToastContext';
import Layout from './components/Layout';
import { ProtectedRoute } from './components/ProtectedRoute';

import LandingPage from './pages/LandingPage';
import LoginPage from './pages/LoginPage';
import RegisterPage from './pages/RegisterPage';
import DashboardPage from './pages/DashboardPage';
import UploadPage from './pages/UploadPage';
import AnalysisPage from './pages/AnalysisPage';
import JobRecommendationsPage from './pages/JobRecommendationsPage';
import SkillGapPage from './pages/SkillGapPage';
import CourseRecommendationsPage from './pages/CourseRecommendationsPage';
import PlacementAnalyticsPage from './pages/PlacementAnalyticsPage';
import TpoBulkRankingPage from './pages/TpoBulkRankingPage';
import HistoryPage from './pages/HistoryPage';
import ProfilePage from './pages/ProfilePage';
import AdminDashboardPage from './pages/AdminDashboardPage';

export default function App() {
  return (
    <ThemeProvider>
      <ToastProvider>
        <AuthProvider>
          <BrowserRouter>
            <Routes>
              {/* Public Routes */}
              <Route path="/" element={<LandingPage />} />
              <Route path="/login" element={<LoginPage />} />
              <Route path="/register" element={<RegisterPage />} />

              {/* Authenticated User Routes */}
              <Route element={<ProtectedRoute />}>
                <Route element={<Layout />}>
                  <Route path="/dashboard" element={<DashboardPage />} />
                  <Route path="/upload" element={<UploadPage />} />
                  <Route path="/analysis" element={<AnalysisPage />} />
                  <Route path="/analysis/:id" element={<AnalysisPage />} />
                  <Route path="/jobs" element={<JobRecommendationsPage />} />
                  <Route path="/skill-gap" element={<SkillGapPage />} />
                  <Route path="/courses" element={<CourseRecommendationsPage />} />
                  <Route path="/placement-analytics" element={<PlacementAnalyticsPage />} />
                  <Route path="/tpo-ranking" element={<TpoBulkRankingPage />} />
                  <Route path="/history" element={<HistoryPage />} />
                  <Route path="/profile" element={<ProfilePage />} />
                </Route>
              </Route>

              {/* Admin-Only Route */}
              <Route element={<ProtectedRoute adminOnly />}>
                <Route element={<Layout />}>
                  <Route path="/admin" element={<AdminDashboardPage />} />
                </Route>
              </Route>

              <Route path="*" element={<Navigate to="/" replace />} />
            </Routes>
          </BrowserRouter>
        </AuthProvider>
      </ToastProvider>
    </ThemeProvider>
  );
}
