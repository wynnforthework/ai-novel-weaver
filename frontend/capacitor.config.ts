import { CapacitorConfig } from '@capacitor/cli';

const config: CapacitorConfig = {
  appId: 'com.ainovelweaver.app',
  appName: 'AI小说编织者',
  webDir: 'out',
  server: {
    androidScheme: 'http',
    url: 'http://192.168.31.112:3000',
    cleartext: true
  },
  plugins: {
    StatusBar: {
      style: 'LIGHT' as any,
      backgroundColor: '#3b82f6'
    },
    Keyboard: {
      resize: 'body' as any,
      style: 'DARK' as any,
      resizeOnFullScreen: true
    },
    Share: {
      enabled: false
    }
  },
  android: {
    buildOptions: {
      keystorePath: "C:\\Users\\Administrator\\Documents\\peoplentrepreneurs.keystore",
      keystorePassword: "123456",
      keystoreAlias: "people",
      keystoreAliasPassword: "123456"
    }
  }
};

export default config;