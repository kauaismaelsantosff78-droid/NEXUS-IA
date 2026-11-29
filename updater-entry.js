import { Capacitor } from '@capacitor/core';
import { CapacitorUpdater } from '@capgo/capacitor-updater';

if (Capacitor.isNativePlatform()) {
  document.addEventListener('DOMContentLoaded', async () => {
    try {
      await CapacitorUpdater.notifyAppReady();
      console.log('NexIA pronta para atualizações!');
    } catch (error) {
      console.error('Erro no atualizador:', error);
    }
  });
}
