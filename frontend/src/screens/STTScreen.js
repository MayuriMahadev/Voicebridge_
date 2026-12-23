import React, { useState } from 'react';
import { View, Text, TouchableOpacity, StyleSheet, ScrollView, SafeAreaView, Platform } from 'react-native';
import { MaterialCommunityIcons } from '@expo/vector-icons';
import { sttService } from '../services/api';

export default function STTScreen() {
    const [isListening, setIsListening] = useState(false);
    const [transcript, setTranscript] = useState("");

    // import moved to top

    const toggleListening = async () => {
        if (isListening) {
            setIsListening(false);
            return;
        }

        setIsListening(true);
        setTranscript("Listening... (Speak now)");

        if (Platform.OS === 'web' && (window.SpeechRecognition || window.webkitSpeechRecognition)) {
            const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
            const recognition = new SpeechRecognition();
            recognition.continuous = false;
            recognition.interimResults = false;
            recognition.lang = 'en-US';

            recognition.onresult = async (event) => {
                const text = event.results[0][0].transcript;
                setTranscript("Sending speech to backend...");
                setIsListening(false);
                try {
                    const resultText = await sttService.transcribe(text);
                    setTranscript(resultText);
                } catch (e) {
                    console.error("Backend sync failed", e);
                    setTranscript(text);
                }
            };

            recognition.onerror = (event) => {
                setTranscript("Error: " + event.error);
                setIsListening(false);
            };

            recognition.onend = () => setIsListening(false);
            recognition.start();
        } else {
            setTranscript("Listening not available on this platform.");
            try {
                const resultText = await sttService.transcribe('Hello from the app');
                setTranscript(resultText);
            } catch (error) {
                setTranscript("Error connecting to backend.");
            } finally {
                setIsListening(false);
            }
        }
    };

    return (
        <SafeAreaView style={styles.container}>
            <View style={styles.cardContainer}>
                <ScrollView contentContainerStyle={styles.scrollContent}>
                    {transcript ? (
                        <Text style={styles.transcriptText}>{transcript}</Text>
                    ) : (
                        <View style={styles.placeholderContainer}>
                            <View style={styles.line} />
                            <View style={[styles.line, { width: '60%' }]} />
                        </View>
                    )}
                </ScrollView>

                <View style={styles.statusContainer}>
                    <Text style={styles.statusText}>
                        {isListening ? "Microphone On" : "Microphone Off"}
                    </Text>
                </View>
            </View>

            <View style={styles.controls}>
                <TouchableOpacity
                    style={[styles.micButton, isListening && styles.listeningButton]}
                    onPress={toggleListening}
                    activeOpacity={0.8}
                >
                    <MaterialCommunityIcons
                        name={isListening ? "microphone-off" : "microphone"}
                        size={40}
                        color={isListening ? "#fff" : "#333"}
                    />
                </TouchableOpacity>
            </View>
        </SafeAreaView>
    );
}

const styles = StyleSheet.create({
    container: {
        flex: 1,
        backgroundColor: '#fff',
        padding: 20,
    },
    cardContainer: {
        flex: 1,
        backgroundColor: '#fff',
        borderRadius: 20,
        borderWidth: 1,
        borderColor: '#000',
        marginBottom: 30,
        overflow: 'hidden',
    },
    scrollContent: {
        padding: 24,
    },
    placeholderContainer: {
        marginTop: 40,
        gap: 20,
    },
    line: {
        height: 4,
        backgroundColor: '#E0E0E0',
        borderRadius: 2,
        width: '80%',
    },
    transcriptText: {
        fontSize: 24,
        fontWeight: '500',
        color: '#333',
        lineHeight: 34,
    },
    statusContainer: {
        padding: 15,
        borderTopWidth: 1,
        borderTopColor: '#000',
        alignItems: 'center',
        backgroundColor: '#fafafa',
    },
    statusText: {
        fontSize: 16,
        fontWeight: '600',
        color: '#333',
    },
    controls: {
        alignItems: 'center',
        justifyContent: 'center',
        paddingBottom: 20,
    },
    micButton: {
        width: 80,
        height: 80,
        borderRadius: 40,
        backgroundColor: '#E0E0E0',
        justifyContent: 'center',
        alignItems: 'center',
        borderWidth: 1,
        borderColor: '#ccc',
    },
    listeningButton: {
        backgroundColor: '#FF6B6B',
        borderColor: '#FF6B6B',
    },
});
