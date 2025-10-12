import { useState } from 'react';

interface OnboardingStep {
  title: string;
  component: React.ComponentType<any>;
}

const AdminSetup = () => {
  const [formData, setFormData] = useState({
    username: '',
    email: '',
    password: '',
    confirmPassword: '',
  });

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-bold text-primary-900">Admin Account Setup</h2>
      <div className="space-y-4">
        <input
          type="text"
          placeholder="Username"
          className="w-full p-2 border rounded-lg"
          value={formData.username}
          onChange={(e) => setFormData({ ...formData, username: e.target.value })}
        />
        <input
          type="email"
          placeholder="Email"
          className="w-full p-2 border rounded-lg"
          value={formData.email}
          onChange={(e) => setFormData({ ...formData, email: e.target.value })}
        />
        <input
          type="password"
          placeholder="Password"
          className="w-full p-2 border rounded-lg"
          value={formData.password}
          onChange={(e) => setFormData({ ...formData, password: e.target.value })}
        />
        <input
          type="password"
          placeholder="Confirm Password"
          className="w-full p-2 border rounded-lg"
          value={formData.confirmPassword}
          onChange={(e) => setFormData({ ...formData, confirmPassword: e.target.value })}
        />
      </div>
    </div>
  );
};

const AISetup = () => {
  const [provider, setProvider] = useState('gemini');
  const [apiKey, setApiKey] = useState('');

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-bold text-primary-900">AI Configuration</h2>
      <div className="space-y-4">
        <select
          className="w-full p-2 border rounded-lg"
          value={provider}
          onChange={(e) => setProvider(e.target.value)}
        >
          <option value="gemini">Google Gemini</option>
          <option value="openai">OpenAI</option>
          <option value="anthropic">Anthropic</option>
        </select>
        <input
          type="password"
          placeholder="API Key"
          className="w-full p-2 border rounded-lg"
          value={apiKey}
          onChange={(e) => setApiKey(e.target.value)}
        />
      </div>
    </div>
  );
};

const Preferences = () => {
  const [preferences, setPreferences] = useState({
    theme: 'light',
    musicFolder: '',
    downloadFolder: '',
  });

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-bold text-primary-900">User Preferences</h2>
      <div className="space-y-4">
        <select
          className="w-full p-2 border rounded-lg"
          value={preferences.theme}
          onChange={(e) => setPreferences({ ...preferences, theme: e.target.value })}
        >
          <option value="light">Light Theme</option>
          <option value="dark">Dark Theme</option>
        </select>
        <input
          type="text"
          placeholder="Default Music Folder"
          className="w-full p-2 border rounded-lg"
          value={preferences.musicFolder}
          onChange={(e) => setPreferences({ ...preferences, musicFolder: e.target.value })}
        />
        <input
          type="text"
          placeholder="Default Download Folder"
          className="w-full p-2 border rounded-lg"
          value={preferences.downloadFolder}
          onChange={(e) => setPreferences({ ...preferences, downloadFolder: e.target.value })}
        />
      </div>
    </div>
  );
};

export const Onboarding = () => {
  const [currentStep, setCurrentStep] = useState(0);

  const steps: OnboardingStep[] = [
    { title: 'Admin Setup', component: AdminSetup },
    { title: 'AI Configuration', component: AISetup },
    { title: 'Preferences', component: Preferences },
  ];

  const CurrentStepComponent = steps[currentStep].component;

  return (
    <div className="min-h-screen bg-gradient-to-br from-primary-50 to-secondary-50">
      <div className="max-w-2xl mx-auto pt-16 px-4">
        <div className="bg-white rounded-2xl shadow-xl p-8">
          <div className="mb-8">
            <div className="flex justify-between mb-4">
              {steps.map((step, index) => (
                <div
                  key={step.title}
                  className={`flex items-center ${
                    index <= currentStep ? 'text-primary-600' : 'text-gray-400'
                  }`}
                >
                  <div
                    className={`w-8 h-8 rounded-full flex items-center justify-center ${
                      index <= currentStep ? 'bg-primary-600 text-white' : 'bg-gray-200'
                    }`}
                  >
                    {index + 1}
                  </div>
                  <span className="ml-2">{step.title}</span>
                </div>
              ))}
            </div>
          </div>

          <CurrentStepComponent />

          <div className="mt-8 flex justify-between">
            <button
              className={`px-6 py-2 rounded-lg ${
                currentStep === 0
                  ? 'bg-gray-200 text-gray-400'
                  : 'bg-secondary-600 text-white hover:bg-secondary-700'
              }`}
              onClick={() => setCurrentStep(Math.max(0, currentStep - 1))}
              disabled={currentStep === 0}
            >
              Previous
            </button>
            <button
              className="px-6 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700"
              onClick={() =>
                currentStep < steps.length - 1
                  ? setCurrentStep(currentStep + 1)
                  : console.log('Complete onboarding')
              }
            >
              {currentStep < steps.length - 1 ? 'Next' : 'Get Started'}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};