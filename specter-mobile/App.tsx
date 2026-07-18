import React from 'react';
import { StyleSheet, Text, View, SafeAreaView, StatusBar, TouchableOpacity } from 'react-native';

export default function App() {
  return (
    <SafeAreaView style={styles.container}>
      <StatusBar barStyle="light-content" />
      <View style={styles.header}>
        <Text style={styles.headerTitle}>Specter AI Mobile</Text>
        <View style={styles.statusDot} />
      </View>
      
      <View style={styles.content}>
        <View style={styles.card}>
          <Text style={styles.cardTitle}>Agent Run Status</Text>
          <Text style={styles.cardValue}>3 Online</Text>
          <Text style={styles.cardSubtext}>Telemetry active, monitoring WebSocket port 4000</Text>
        </View>

        <View style={styles.card}>
          <Text style={styles.cardTitle}>Resource Usage</Text>
          <Text style={styles.cardValue}>42% CPU</Text>
          <Text style={styles.cardSubtext}>Using local Ollama inference engine</Text>
        </View>
        
        <TouchableOpacity style={styles.button}>
          <Text style={styles.buttonText}>Ping Kernel</Text>
        </TouchableOpacity>
      </View>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#07080c',
  },
  header: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    paddingHorizontal: 24,
    paddingVertical: 20,
    borderBottomWidth: 1,
    borderBottomColor: 'rgba(255,255,255,0.08)',
  },
  headerTitle: {
    fontSize: 22,
    fontWeight: '800',
    color: '#f8f9fa',
  },
  statusDot: {
    width: 10,
    height: 10,
    borderRadius: 5,
    backgroundColor: '#27c93f',
    shadowColor: '#27c93f',
    shadowOffset: { width: 0, height: 0 },
    shadowOpacity: 0.8,
    shadowRadius: 5,
  },
  content: {
    flex: 1,
    padding: 24,
    justifyContent: 'center',
    gap: 16,
  },
  card: {
    backgroundColor: '#12131b',
    borderWidth: 1,
    borderColor: 'rgba(255,255,255,0.08)',
    borderRadius: 16,
    padding: 20,
  },
  cardTitle: {
    fontSize: 14,
    color: '#8e9aa8',
    fontWeight: '500',
    marginBottom: 8,
  },
  cardValue: {
    fontSize: 28,
    color: '#00d2ff',
    fontWeight: '800',
    marginBottom: 8,
  },
  cardSubtext: {
    fontSize: 12,
    color: '#6c757d',
  },
  button: {
    backgroundColor: '#00d2ff',
    borderRadius: 8,
    paddingVertical: 14,
    alignItems: 'center',
    marginTop: 20,
  },
  buttonText: {
    color: '#000',
    fontWeight: '700',
    fontSize: 16,
  },
});
