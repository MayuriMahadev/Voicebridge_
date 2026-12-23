import React from 'react';
import { NavigationContainer } from '@react-navigation/native';
import { createStackNavigator } from '@react-navigation/stack';
import HomeScreen from './src/screens/HomeScreen';
import STTScreen from './src/screens/STTScreen';
import TTSScreen from './src/screens/TTSScreen';
import ChatScreen from './src/screens/ChatScreen';
import SettingsScreen from './src/screens/SettingsScreen';

const Stack = createStackNavigator();

export default function App() {
    return (
        <NavigationContainer>
            <Stack.Navigator
                initialRouteName="Home"
                screenOptions={{
                    headerStyle: { backgroundColor: '#fff', shadowColor: 'transparent', elevation: 0 },
                    headerTintColor: '#333',
                    headerTitleStyle: { fontWeight: '700', fontSize: 18 },
                    headerBackTitleVisible: false,
                }}
            >
                <Stack.Screen name="Home" component={HomeScreen} options={{ headerShown: false }} />
                <Stack.Screen name="STT" component={STTScreen} options={{ title: 'Listen & Convert' }} />
                <Stack.Screen name="TTS" component={TTSScreen} options={{ title: 'Type & Speak' }} />
                <Stack.Screen name="Chat" component={ChatScreen} options={{ title: 'Chat with AI Assistant' }} />
                <Stack.Screen name="Settings" component={SettingsScreen} options={{ title: 'Tools/Settings' }} />
            </Stack.Navigator>
        </NavigationContainer>
    );
}
