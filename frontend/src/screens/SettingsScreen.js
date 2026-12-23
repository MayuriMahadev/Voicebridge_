import React, { useState } from 'react';
import { View, Text, Switch, StyleSheet, TouchableOpacity, ScrollView } from 'react-native';
import { MaterialIcons, FontAwesome5 } from '@expo/vector-icons';

export default function SettingsScreen() {
    const [isDarkMode, setIsDarkMode] = useState(false);
    const [largeText, setLargeText] = useState(false);
    const [hapticFeedback, setHapticFeedback] = useState(true);

    const SettingItem = ({ icon, title, value, onToggle, type = "switch" }) => (
        <View style={styles.settingItem}>
            <View style={styles.settingLeft}>
                <View style={styles.iconContainer}>
                    <MaterialIcons name={icon} size={24} color="#555" />
                </View>
                <Text style={styles.settingText}>{title}</Text>
            </View>
            {type === "switch" ? (
                <Switch
                    trackColor={{ false: "#767577", true: "#4ECDC4" }}
                    thumbColor={value ? "#f4f3f4" : "#f4f3f4"}
                    onValueChange={onToggle}
                    value={value}
                />
            ) : (
                <MaterialIcons name="chevron-right" size={24} color="#ccc" />
            )}
        </View>
    );

    return (
        <ScrollView style={styles.container}>
            <Text style={styles.headerTitle}>Tools & Settings</Text>

            <View style={styles.section}>
                <Text style={styles.sectionHeader}>ACCESSIBILITY</Text>
                <SettingItem
                    icon="format-size"
                    title="Large Text Mode"
                    value={largeText}
                    onToggle={() => setLargeText(!largeText)}
                />
                <SettingItem
                    icon="vibration"
                    title="Haptic Feedback"
                    value={hapticFeedback}
                    onToggle={() => setHapticFeedback(!hapticFeedback)}
                />
            </View>

            <View style={styles.section}>
                <Text style={styles.sectionHeader}>VOICE & AUDIO</Text>
                <SettingItem
                    icon="record-voice-over"
                    title="Voice Selection"
                    type="link"
                />
                <SettingItem
                    icon="speed"
                    title="Speech Rate"
                    type="link"
                />
            </View>

            <View style={styles.section}>
                <Text style={styles.sectionHeader}>APP PREFERENCES</Text>
                <SettingItem
                    icon="brightness-6"
                    title="Dark Mode"
                    value={isDarkMode}
                    onToggle={() => setIsDarkMode(!isDarkMode)}
                />
            </View>

            <TouchableOpacity style={styles.helpButton}>
                <Text style={styles.helpButtonText}>Get Help / Tutorial</Text>
            </TouchableOpacity>
        </ScrollView>
    );
}

const styles = StyleSheet.create({
    container: {
        flex: 1,
        backgroundColor: '#F7F7F7',
        padding: 20,
    },
    headerTitle: {
        fontSize: 34,
        fontWeight: 'bold',
        color: '#333',
        marginBottom: 30,
        marginTop: 10,
    },
    section: {
        marginBottom: 25,
        backgroundColor: '#fff',
        borderRadius: 12,
        overflow: 'hidden',
        paddingVertical: 5,
        shadowColor: "#000",
        shadowOffset: { width: 0, height: 1 },
        shadowOpacity: 0.05,
        shadowRadius: 2,
        elevation: 2,
    },
    sectionHeader: {
        fontSize: 13,
        fontWeight: '600',
        color: '#888',
        marginLeft: 15,
        marginTop: 10,
        marginBottom: 5,
        letterSpacing: 0.5,
    },
    settingItem: {
        flexDirection: 'row',
        alignItems: 'center',
        justifyContent: 'space-between',
        paddingVertical: 12,
        paddingHorizontal: 15,
        borderBottomWidth: 1,
        borderBottomColor: '#f0f0f0',
    },
    settingLeft: {
        flexDirection: 'row',
        alignItems: 'center',
    },
    iconContainer: {
        width: 32,
        alignItems: 'center',
        marginRight: 10,
    },
    settingText: {
        fontSize: 17,
        color: '#333',
    },
    helpButton: {
        marginTop: 10,
        marginBottom: 40,
        alignItems: 'center',
        padding: 15,
    },
    helpButtonText: {
        color: '#4a90e2',
        fontSize: 16,
        fontWeight: '600',
    },
});
