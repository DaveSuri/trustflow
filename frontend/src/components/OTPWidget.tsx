import { useEffect, useRef } from 'react';

interface OTPWidgetProps {
  widgetId: string;
  identifier?: string;
  onSuccess: (data: { token: string }) => void;
  onFailure: (error: any) => void;
}

declare global {
  interface Window {
    initSendOTP?: (config: any) => void;
  }
}

export default function OTPWidget({ widgetId, identifier, onSuccess, onFailure }: OTPWidgetProps) {
  const scriptLoadedRef = useRef(false);

  useEffect(() => {
    if (scriptLoadedRef.current) return;

    const loadOTPScript = (urls: string[]) => {
      let i = 0;
      const attempt = () => {
        const s = document.createElement('script');
        s.src = urls[i];
        s.async = true;
        s.onload = () => {
          if (typeof window.initSendOTP === 'function') {
            const configuration = {
              widgetId: widgetId,
              identifier: identifier,
              exposeMethods: false,
              success: (data: any) => {
                onSuccess(data);
              },
              failure: (error: any) => {
                onFailure(error);
              },
            };
            window.initSendOTP(configuration);
          }
        };
        s.onerror = () => {
          i++;
          if (i < urls.length) {
            attempt();
          } else {
            onFailure(new Error('Failed to load OTP script'));
          }
        };
        document.head.appendChild(s);
      };
      attempt();
    };

    loadOTPScript([
      'https://verify.msg91.com/otp-provider.js',
      'https://verify.phone91.com/otp-provider.js'
    ]);

    scriptLoadedRef.current = true;

    return () => {
      // Cleanup if needed
    };
  }, [widgetId, identifier, onSuccess, onFailure]);

  return null; // Widget renders via script
}
