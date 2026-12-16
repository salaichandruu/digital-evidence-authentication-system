import React from "react";
import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { AuthProvider, useAuth } from "./context/AuthContext";
import { Layout } from "./components/Layout";
import { ProtectedRoute } from "./components/ProtectedRoute";
import { LoginPage } from "./pages/LoginPage";
import { AdminDashboardPage, InvestigatorDashboardPage } from "./pages/DashboardPages";
import { UserManagementPage } from "./pages/UserManagementPage";
import { InvestigationListPage } from "./pages/InvestigationListPage";
import { CreateInvestigationPage } from "./pages/CreateInvestigationPage";
import { EvidenceUploadPage } from "./pages/EvidenceUploadPage";
import { EvidenceRepositoryPage } from "./pages/EvidenceRepositoryPage";
import { IntegrityVerificationPage } from "./pages/IntegrityVerificationPage";
import { ImageAnalysisPage } from "./pages/ImageAnalysisPage";
import { ELAVisualizationPage } from "./pages/ELAVisualizationPage";
import { CNNAnalysisPage } from "./pages/CNNAnalysisPage";
import { PHashComparisonPage } from "./pages/PHashComparisonPage";
import { VideoAnalysisPage } from "./pages/VideoAnalysisPage";
import { MetadataAnalysisPage } from "./pages/MetadataAnalysisPage";
import { EvidenceComparisonPage } from "./pages/EvidenceComparisonPage";
import { ChainOfCustodyPage } from "./pages/ChainOfCustodyPage";
import { ForensicReportsPage } from "./pages/ForensicReportsPage";
import { NotificationsPage } from "./pages/NotificationsPage";
import { ProfileSettingsPage } from "./pages/ProfileSettingsPage";

const RootRedirect: React.FC = () => {
  const { user, loading } = useAuth();
  if (loading) return null;
  if (!user) return <Navigate to="/login" replace />;
  return <Navigate to={user.role === "ADMIN" ? "/admin-dashboard" : "/dashboard"} replace />;
};

export function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/login" element={<LoginPage />} />
          <Route path="/" element={<RootRedirect />} />

          <Route element={<ProtectedRoute allowedRoles={["ADMIN"]} />}>
            <Route element={<Layout />}>
              <Route path="/admin-dashboard" element={<AdminDashboardPage />} />
              <Route path="/users" element={<UserManagementPage />} />
            </Route>
          </Route>

          <Route element={<ProtectedRoute allowedRoles={["ADMIN", "INVESTIGATOR"]} />}>
            <Route element={<Layout />}>
              <Route path="/dashboard" element={<InvestigatorDashboardPage />} />
              <Route path="/investigations" element={<InvestigationListPage />} />
              <Route path="/investigations/new" element={<CreateInvestigationPage />} />
              <Route path="/evidence/upload" element={<EvidenceUploadPage />} />
              <Route path="/evidence" element={<EvidenceRepositoryPage />} />
              <Route path="/integrity" element={<IntegrityVerificationPage />} />
              <Route path="/forensics/image" element={<ImageAnalysisPage />} />
              <Route path="/forensics/ela" element={<ELAVisualizationPage />} />
              <Route path="/forensics/cnn" element={<CNNAnalysisPage />} />
              <Route path="/forensics/phash" element={<PHashComparisonPage />} />
              <Route path="/forensics/video" element={<VideoAnalysisPage />} />
              <Route path="/forensics/metadata" element={<MetadataAnalysisPage />} />
              <Route path="/forensics/compare" element={<EvidenceComparisonPage />} />
              <Route path="/custody" element={<ChainOfCustodyPage />} />
              <Route path="/reports" element={<ForensicReportsPage />} />
              <Route path="/notifications" element={<NotificationsPage />} />
              <Route path="/profile" element={<ProfileSettingsPage />} />
            </Route>
          </Route>

          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
}

export default App;
