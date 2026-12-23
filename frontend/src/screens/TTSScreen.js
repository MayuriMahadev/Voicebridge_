import React, { useState } from 'react';
import { View, TextInput, TouchableOpacity, Text, StyleSheet, KeyboardAvoidingView, Platform } from 'react-native';
import * as Speech from 'expo-speech';
import { ttsService } from '../services/api';

export default function TTSScreen() {
    const [text, setText] = useState("");

    // import moved to top

    const speak = async () => {
        if (!text.trim()) return;

        try {
            console.log("Sending TTS request to backend:", text);
            await ttsService.speak(text);
            Speech.speak(text);
        } catch (error) {
            console.log(error);
            alert("Error sending to backend");
        }
    };

    return (
        <KeyboardAvoidingView
            behavior={Platform.OS === "ios" ? "padding" : "height"}
            style={styles.container}
        >
            <View style={styles.inputContainer}>
                <TextInput
                    style={styles.input}
                    placeholder="Type what you want to say..."
                    value={text}
                    onChangeText={setText}
                    multiline
                    textAlignVertical="top"
                />
            </View>

            <TouchableOpacity style={styles.speakButton} onPress={speak}>
                <Text style={styles.speakButtonText}>🗣️ Speak</Text>
            </TouchableOpacity>

            <Text style={styles.hint}>Quick Phrases</Text>
            <View style={styles.quickPhrases}>
                <TouchableOpacity style={styles.chip} onPress={() => setText("Hello! How are you?")}>
                    <Text style={styles.chipText}>Hello!</Text>
                </TouchableOpacity>
                <TouchableOpacity style={styles.chip} onPress={() => setText("I need help, please.")}>
                    <Text style={styles.chipText}>Help</Text>
                </TouchableOpacity>
                <TouchableOpacity style={styles.chip} onPress={() => setText("Thank you very much.")}>
                    <Text style={styles.chipText}>Thanks</Text>
                </TouchableOpacity>
            </View>
        </KeyboardAvoidingView>
    );
}

const styles = StyleSheet.create({
    container: {
        flex: 1,
        padding: 20,
        backgroundColor: '#fff',
    },
    inputContainer: {
        flex: 1,
        marginBottom: 20,
    },
    input: {
        flex: 1,
        backgroundColor: '#f5f5f5',
        borderRadius: 15,
        padding: 20,
        fontSize: 24,
        color: '#333',
    },
    speakButton: {
        backgroundColor: '#4ECDC4',
        padding: 20,
        borderRadius: 15,
        alignItems: 'center',
        marginBottom: 30,
        shadowColor: "#000",
        shadowOffset: { width: 0, height: 2 },
        shadowOpacity: 0.25,
        shadowRadius: 3.84,
        elevation: 5,
    },
    speakButtonText: {
        color: '#fff',
        fontSize: 22,
        fontWeight: 'bold',
    },
    hint: {
        fontSize: 16,
        color: '#999',
        marginBottom: 10,
    },
    quickPhrases: {
        flexDirection: 'row',
        flexWrap: 'wrap',
    },
    chip: {
        backgroundColor: '#E0E0E0',
        paddingVertical: 10,
        paddingHorizontal: 20,
        borderRadius: 20,
        marginRight: 10,
        marginBottom: 10,
    },
    chipText: {
        fontSize: 16,
        color: '#555',
    },
});
