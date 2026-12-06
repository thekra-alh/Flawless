import { Routes } from '@angular/router';
import { LandingComponent } from './pages/landing/landing';
import { AuthComponent } from './pages/auth/auth';
import { SurveyComponent } from './pages/survey/survey';
import { CameraComponent } from './pages/camera/camera';
import { ResultsComponent } from './pages/results/results';
import { HistoryComponent } from './pages/history/history';
import { ProfileComponent } from './pages/profile/profile';
import { NotificationsComponent } from './pages/notifications/notifications';
import { PersonalInfoComponent } from './pages/personal-info/personal-info';
import { PrivacyComponent } from './pages/privacy/privacy';
import { HelpComponent } from './pages/help/help';

export const routes: Routes = [
  { path: '', component: LandingComponent },
  { path: 'auth', component: AuthComponent },
  { path: 'survey', component: SurveyComponent },
  { path: 'camera', component: CameraComponent },
  { path: 'results', component: ResultsComponent },
  { path: 'history', component: HistoryComponent },
  { path: 'profile', component: ProfileComponent },
  { path: 'notifications', component: NotificationsComponent },
  { path: 'personal-info', component: PersonalInfoComponent },
  { path: 'privacy', component: PrivacyComponent },
  { path: 'help', component: HelpComponent },
  { path: '**', redirectTo: '' }
];
