import React, { useState, useEffect } from 'react';
import { View, TextInput, TouchableOpacity, Text, StyleSheet, FlatList, KeyboardAvoidingView, Platform, SafeAreaView, ActivityIndicator } from 'react-native';
import { Ionicons } from '@expo/vector-icons'; // Using Ionicons for the back arrow
import { chatService } from '../services/api';

export default function ChatScreen({ navigation }) {
    const [messages, setMessages] = useState([
        { id: '1', role: 'system', content: 'Hello, how can I help you?' }
    ]);
    const [inputText, setInputText] = useState("");
    const [isLoading, setIsLoading] = useState(false);

    // Custom Header to match typical stack nav but with wireframe look if needed, 
    // though App.js header handles the Title. 
    // We will rely on App.js navigation header for the back button and title "< Chat".

    const sendMessage = async () => {
        if (!inputText.trim()) return;

        const userMsg = { id: Date.now().toString(), role: 'user', content: inputText };
        setMessages(prev => [...prev, userMsg]);
        setInputText("");
        setIsLoading(true);

        try {
            // Prepare messages for backend (exclude IDs if needed by strict Pydantic models, but our service handles List[Message])
            // The backend expects list of {role, content}
            const apiMessages = [...messages, userMsg].map(m => ({ role: m.role, content: m.content }));

            const responseText = await chatService.sendMessage(apiMessages);

            const aiMsg = {
                id: (Date.now() + 1).toString(),
                role: 'system',
                content: responseText
            };
            setMessages(prev => [...prev, aiMsg]);
        } catch (error) {
            console.error("Failed to send message", error);
            const errorMsg = {
                id: Date.now().toString(),
                role: 'system',
                content: "Error connecting to server."
            };
            setMessages(prev => [...prev, errorMsg]);
        } finally {
            setIsLoading(false);
        }
    };

    const renderItem = ({ item }) => (
        <View style={[
            styles.messageBubble,
            item.role === 'user' ? styles.userBubble : styles.aiBubble
        ]}>
            <Text style={[
                styles.messageText,
                item.role === 'user' ? styles.userText : styles.aiText
            ]}>
                {item.content}
            </Text>
        </View>
    );

    return (
        <SafeAreaView style={styles.container}>
            <FlatList
                data={messages}
                renderItem={renderItem}
                keyExtractor={item => item.id}
                contentContainerStyle={styles.listContent}
            />

            <KeyboardAvoidingView
                behavior={Platform.OS === "ios" ? "padding" : "height"}
                keyboardVerticalOffset={Platform.OS === "ios" ? 90 : 0}
                style={styles.inputWrapper}
            >
                <View style={styles.inputContainer}>
                    <TextInput
                        style={styles.input}
                        placeholder="Message"
                        value={inputText}
                        onChangeText={setInputText}
                        placeholderTextColor="#999"
                    />
                    {/* Wireframe doesn't explicitly show a send button, usually Enter or hidden. 
                        We keep a subtle send button for usability. */}
                    <TouchableOpacity onPress={sendMessage} disabled={isLoading} style={styles.sendButton}>
                        {isLoading ? <ActivityIndicator size="small" color="#000" /> : <Text style={styles.sendText}>Send</Text>}
                    </TouchableOpacity>
                </View>
            </KeyboardAvoidingView>
        </SafeAreaView>
    );
}

const styles = StyleSheet.create({
    container: {
        flex: 1,
        backgroundColor: '#fff',
    },
    listContent: {
        padding: 20,
        paddingBottom: 20,
    },
    messageBubble: {
        maxWidth: '80%',
        padding: 12,
        borderRadius: 8, // Less rounded to match wireframe sketchiness
        marginBottom: 15,
        borderWidth: 1,
        borderColor: '#000',
    },
    userBubble: {
        alignSelf: 'flex-end',
        backgroundColor: '#999', // Gray for user (as per wireframe "Darker grey")
        borderColor: '#999',
    },
    aiBubble: {
        alignSelf: 'flex-start',
        backgroundColor: '#fff', // White for AI
    },
    messageText: {
        fontSize: 16,
    },
    userText: {
        color: '#fff',
    },
    aiText: {
        color: '#000',
    },
    inputWrapper: {
        borderTopWidth: 1,
        borderTopColor: '#000',
        padding: 15,
        backgroundColor: '#fff',
    },
    inputContainer: {
        flexDirection: 'row',
        alignItems: 'center',
        borderWidth: 1,
        borderColor: '#000',
        borderRadius: 25,
        paddingHorizontal: 15,
        height: 50,
    },
    input: {
        flex: 1,
        fontSize: 16,
        color: '#000',
    },
    sendButton: {
        marginLeft: 10,
    },
    sendText: {
        fontWeight: 'bold',
        color: '#000',
    }
});
