import axios from 'axios';
import { Platform } from 'react-native';

// Android emulator reaches the host machine at 10.0.2.2.
// Physical devices should use the computer's LAN IP instead.
const BASE_URL = Platform.OS === 'android'
    ? 'http://10.0.2.2:8000'
    : 'http://127.0.0.1:8000';

const api = axios.create({
    baseURL: BASE_URL,
    headers: {
        'Content-Type': 'application/json',
    },
});

export const chatService = {
    sendMessage: async (messages, sessionId = 'expo') => {
        try {
            const lastMessage = messages[messages.length - 1]?.content || '';
            const response = await api.post('/chat', {
                message: lastMessage,
                session_id: sessionId,
            });
            return response.data.reply;
        } catch (error) {
            console.error("Chat Error:", error);
            throw error;
        }
    },
};

export const sttService = {
    // Recognized browser speech is submitted as text for backend logging.
    transcribe: async (text = "") => {
        try {
            const response = await api.post('/chat', {
                message: `I heard: ${text || 'No speech detected'}`,
                session_id: 'expo-stt',
            });
            return text || response.data.reply;
        } catch (error) {
            console.error("STT Error:", error);
            throw error;
        }
    }
};

export const ttsService = {
    speak: async (text, lang = 'en') => {
        try {
            const response = await api.post('/speak_url', { text, lang });
            return { audio_url: response.data.tts_url };
        } catch (error) {
            console.error("TTS Error:", error);
            throw error;
        }
    }
};

export default api;
