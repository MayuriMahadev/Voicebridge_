import React from 'react';
import { View, Text, TouchableOpacity, StyleSheet, SafeAreaView, ScrollView } from 'react-native';
import { MaterialCommunityIcons, Ionicons, FontAwesome5 } from '@expo/vector-icons';

export default function HomeScreen({ navigation }) {
    const MenuCard = ({ title, subtitle, icon, navigateTo, iconLib = "MaterialCommunityIcons" }) => {
        const IconComponent = iconLib === "Ionicons" ? Ionicons :
            iconLib === "FontAwesome5" ? FontAwesome5 : MaterialCommunityIcons;
        return (
            <TouchableOpacity
                style={styles.card}
                onPress={() => navigation.navigate(navigateTo)}
                activeOpacity={0.6}
            >
                <View style={styles.iconBox}>
                    <IconComponent name={icon} size={28} color="#000" />
                </View>
                <View style={styles.cardContent}>
                    <Text style={styles.cardTitle}>{title}</Text>
                    {subtitle && <Text style={styles.cardSubtitle}>{subtitle}</Text>}
                </View>
                {/* <Ionicons name="chevron-forward" size={24} color="#000" /> */}
            </TouchableOpacity>
        );
    };

    return (
        <SafeAreaView style={styles.container}>
            <View style={styles.header}>
                <Text style={styles.headerTitle}>Home</Text>
            </View>

            <ScrollView contentContainerStyle={styles.scrollContent}>
                <View style={styles.grid}>
                    <MenuCard
                        title="Listen & Convert"
                        icon="microphone-outline"
                        navigateTo="STT"
                    />

                    <MenuCard
                        title="Type & Speak"
                        icon="keyboard-outline"
                        navigateTo="TTS"
                    />

                    <MenuCard
                        title="Chat with AI Assistant"
                        icon="message-outline" // Matches wireframe speech bubble
                        navigateTo="Chat"
                    />

                    <MenuCard
                        title="Tools/Settings"
                        icon="help-circle-outline" // Matches wireframe '?' icon
                        navigateTo="Settings"
                    />
                </View>
            </ScrollView>

            <View style={styles.bottomNav}>
                <TouchableOpacity style={styles.navItem}>
                    <Ionicons name="home-outline" size={28} color="#000" />
                </TouchableOpacity>
                <TouchableOpacity style={styles.navItem}>
                    <Ionicons name="menu-outline" size={28} color="#000" />
                </TouchableOpacity>
                <TouchableOpacity style={styles.navItem}>
                    <Ionicons name="settings-outline" size={28} color="#000" />
                </TouchableOpacity>
            </View>
        </SafeAreaView>
    );
}

const styles = StyleSheet.create({
    container: {
        flex: 1,
        backgroundColor: '#fff',
    },
    header: {
        paddingTop: 50, // Status bar spacing
        paddingBottom: 20,
        paddingHorizontal: 20,
        backgroundColor: '#fff',
    },
    headerTitle: {
        fontSize: 32,
        fontWeight: 'bold',
        color: '#000',
    },
    scrollContent: {
        padding: 20,
    },
    grid: {
        gap: 15,
    },
    card: {
        flexDirection: 'row',
        alignItems: 'center',
        backgroundColor: '#fff',
        paddingVertical: 20,
        paddingHorizontal: 20,
        borderRadius: 12,
        borderWidth: 1.5,
        borderColor: '#000',
        marginBottom: 10,
    },
    iconBox: {
        marginRight: 15,
        width: 30,
        alignItems: 'center',
    },
    cardContent: {
        flex: 1,
    },
    cardTitle: {
        fontSize: 20,
        fontWeight: '600',
        color: '#000',
    },
    cardSubtitle: {
        fontSize: 12,
        color: '#666',
        marginTop: 2,
    },
    bottomNav: {
        flexDirection: 'row',
        justifyContent: 'space-around',
        paddingVertical: 15,
        borderTopWidth: 1,
        borderTopColor: '#000',
        backgroundColor: '#fff',
        position: 'absolute',
        bottom: 0,
        left: 0,
        right: 0,
    },
    navItem: {
        padding: 5,
    },
});
