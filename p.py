"""
Voice Command Recognition using Finite State Machine
Theory of Computation Project

Syntax Definition:
- Commands follow pattern: <wake_word> <device> <action> <value>
- Example: "hey light turn on"
- Tokens: WAKE | DEVICE | ACTION | VALUE | END
"""

import speech_recognition as sr

class VoiceCommandFSM:
    def __init__(self):
        # Define states
        self.states = {
            'q0': 'IDLE',
            'q1': 'WAKE_DETECTED',
            'q2': 'DEVICE_DETECTED',
            'q3': 'ACTION_DETECTED',
            'q4': 'VALUE_DETECTED',
            'q5': 'ACCEPTED',
            'q6': 'REJECTED'
        }
        
        # Define alphabet (input symbols)
        self.alphabet = ['WAKE', 'DEVICE', 'ACTION', 'VALUE', 'END', 'NOISE']
        
        # Initial state
        self.start_state = 'q0'
        
        # Accepting states
        self.accept_states = {'q5'}
        
        # Transition function δ(state, input) -> next_state
        self.transitions = {
            ('q0', 'WAKE'): 'q1',
            ('q0', 'NOISE'): 'q6',
            ('q0', 'DEVICE'): 'q6',
            ('q0', 'ACTION'): 'q6',
            ('q0', 'VALUE'): 'q6',
            
            ('q1', 'DEVICE'): 'q2',
            ('q1', 'WAKE'): 'q6',
            ('q1', 'NOISE'): 'q6',
            ('q1', 'ACTION'): 'q6',
            ('q1', 'VALUE'): 'q6',
            
            ('q2', 'ACTION'): 'q3',
            ('q2', 'DEVICE'): 'q6',
            ('q2', 'WAKE'): 'q6',
            ('q2', 'NOISE'): 'q6',
            ('q2', 'VALUE'): 'q6',
            
            ('q3', 'VALUE'): 'q4',
            ('q3', 'ACTION'): 'q6',
            ('q3', 'DEVICE'): 'q6',
            ('q3', 'WAKE'): 'q6',
            ('q3', 'NOISE'): 'q6',
            
            ('q4', 'END'): 'q5',
            ('q4', 'VALUE'): 'q6',
            ('q4', 'ACTION'): 'q6',
            ('q4', 'DEVICE'): 'q6',
            ('q4', 'WAKE'): 'q6',
        }
        
        # Command vocabulary
        self.wake_words = ['hey']
        self.devices = ['light', 'fan', 'tv', 'ac', 'door', 'window', 'thermostat', 'music']
        self.actions = ['turn', 'set', 'increase', 'decrease', 'open', 'close', 'play', 'stop']
        self.values = ['on', 'off', 'up', 'down', 'high', 'low', 'medium', '1', '2', '3', '4', '5']
        
        # Device states - tracking actual device values
        self.device_states = {
            'light': {'status': 'off', 'brightness': 0},
            'fan': {'status': 'off', 'speed': 0},
            'tv': {'status': 'off', 'volume': 0},
            'ac': {'status': 'off', 'temperature': 24},
            'door': {'status': 'closed'},
            'window': {'status': 'closed'},
            'thermostat': {'status': 'off', 'temperature': 22},
            'music': {'status': 'off', 'volume': 0}
        }
        
        self.current_state = self.start_state
        self.state_history = []
    
    def tokenize(self, command):
        """Convert command string to tokens"""
        words = command.lower().strip().split()
        tokens = []
        
        for word in words:
            if word in self.wake_words:
                tokens.append('WAKE')
            elif word in self.devices:
                tokens.append('DEVICE')
            elif word in self.actions:
                tokens.append('ACTION')
            elif word in self.values or word.isdigit():
                tokens.append('VALUE')
            else:
                tokens.append('NOISE')
        
        tokens.append('END')
        return tokens, words
    
    def transition(self, input_symbol):
        """Execute state transition based on input"""
        key = (self.current_state, input_symbol)
        
        if key in self.transitions:
            next_state = self.transitions[key]
            self.state_history.append({
                'from': self.current_state,
                'input': input_symbol,
                'to': next_state
            })
            self.current_state = next_state
            return True
        else:
            # No valid transition, go to reject state
            self.state_history.append({
                'from': self.current_state,
                'input': input_symbol,
                'to': 'q6'
            })
            self.current_state = 'q6'
            return False
    
    def execute_command(self, words):
        """Execute the actual device command and update states"""
        # Extract components: wake_word device action value
        device = None
        action = None
        value = None
        
        for word in words:
            if word in self.devices:
                device = word
            elif word in self.actions:
                action = word
            elif word in self.values or word.isdigit():
                value = word
        
        if not device or not action or not value:
            return False, "Incomplete command"
        
        # Execute based on device and action
        if device in self.device_states:
            if action == 'turn':
                if value in ['on', 'off']:
                    self.device_states[device]['status'] = value
                    return True, f"{device.upper()} turned {value.upper()}"
            
            elif action == 'set':
                if device in ['ac', 'thermostat'] and value.isdigit():
                    self.device_states[device]['temperature'] = int(value)
                    return True, f"{device.upper()} temperature set to {value}°C"
                elif device in ['fan', 'music', 'tv']:
                    if value in ['high', 'low', 'medium']:
                        level_map = {'low': 1, 'medium': 3, 'high': 5}
                        if 'speed' in self.device_states[device]:
                            self.device_states[device]['speed'] = level_map[value]
                        elif 'volume' in self.device_states[device]:
                            self.device_states[device]['volume'] = level_map[value]
                        return True, f"{device.upper()} set to {value.upper()}"
                    elif value.isdigit():
                        num_val = int(value)
                        if 'brightness' in self.device_states[device]:
                            self.device_states[device]['brightness'] = num_val
                        elif 'speed' in self.device_states[device]:
                            self.device_states[device]['speed'] = num_val
                        elif 'volume' in self.device_states[device]:
                            self.device_states[device]['volume'] = num_val
                        return True, f"{device.upper()} level set to {value}"
            
            elif action in ['open', 'close']:
                if device in ['door', 'window']:
                    if value in ['on', 'up'] and action == 'open':
                        self.device_states[device]['status'] = 'open'
                        return True, f"{device.upper()} opened"
                    elif value in ['off', 'down'] and action == 'close':
                        self.device_states[device]['status'] = 'closed'
                        return True, f"{device.upper()} closed"
            
            elif action == 'increase':
                if 'temperature' in self.device_states[device]:
                    self.device_states[device]['temperature'] += 1
                    return True, f"{device.upper()} temperature increased to {self.device_states[device]['temperature']}°C"
                elif 'volume' in self.device_states[device]:
                    self.device_states[device]['volume'] = min(5, self.device_states[device]['volume'] + 1)
                    return True, f"{device.upper()} volume increased to {self.device_states[device]['volume']}"
            
            elif action == 'decrease':
                if 'temperature' in self.device_states[device]:
                    self.device_states[device]['temperature'] -= 1
                    return True, f"{device.upper()} temperature decreased to {self.device_states[device]['temperature']}°C"
                elif 'volume' in self.device_states[device]:
                    self.device_states[device]['volume'] = max(0, self.device_states[device]['volume'] - 1)
                    return True, f"{device.upper()} volume decreased to {self.device_states[device]['volume']}"
        
        return False, "Command not recognized"
    
    def process(self, command):
        """Process a voice command through the FSM"""
        print(f"\n{'='*70}")
        print(f"Voice Input: '{command}'")
        print(f"{'='*70}")
        
        # Reset FSM
        self.current_state = self.start_state
        self.state_history = []
        
        # Tokenize input
        tokens, words = self.tokenize(command)
        print(f"Tokens: {' → '.join(tokens)}")
        print()
        
        # Process each token
        for i, token in enumerate(tokens):
            state_name = self.states[self.current_state]
            word = words[i] if i < len(words) else 'END'
            
            print(f"State: {self.current_state} ({state_name})")
            print(f"Input: {token} ('{word}')")
            
            self.transition(token)
            
            new_state_name = self.states[self.current_state]
            print(f"→ Next State: {self.current_state} ({new_state_name})")
            print("-" * 50)
        
        # Check if accepted
        accepted = self.current_state in self.accept_states
        
        print(f"\nFinal State: {self.current_state} ({self.states[self.current_state]})")
        
        if accepted:
            print("Command ACCEPTED by FSM")
            # Execute the command
            success, message = self.execute_command(words)
            if success:
                print(f"SUCCESSFULLY EXECUTED: {message}")
            else:
                print(f"Execution Failed: {message}")
        else:
            print("Command REJECTED by FSM")
            success = False
        
        return accepted and success
    
    def show_device_states(self):
        """Display current state of all devices"""
        print("\n" + "="*70)
        print("CURRENT DEVICE STATES")
        print("="*70)
        for device, states in self.device_states.items():
            print(f"\n{device.upper()}:")
            for key, value in states.items():
                print(f"   {key.capitalize()}: {value}")
        print("="*70)
    
    def show_state_diagram(self):
        """Display the state diagram"""
        print("\n" + "="*70)
        print("STATE DIAGRAM")
        print("="*70)
        print(f"Initial State: {self.start_state}")
        print(f"Accept States: {self.accept_states}")
        print(f"\nStates:")
        for state, name in self.states.items():
            marker = "→" if state == self.start_state else " "
            marker += "*" if state in self.accept_states else " "
            print(f"  {marker} {state}: {name}")
    
    def show_grammar(self):
        """Display the grammar rules"""
        print("\n" + "="*70)
        print("GRAMMAR RULES")
        print("="*70)
        print("S → WAKE DEVICE ACTION VALUE")
        print("\nWAKE → 'hey'")
        print("DEVICE → 'light' | 'fan' | 'tv' | 'ac' | 'door' | 'window' | 'thermostat' | 'music'")
        print("ACTION → 'turn' | 'set' | 'increase' | 'decrease' | 'open' | 'close'")
        print("VALUE → 'on' | 'off' | 'up' | 'down' | 'high' | 'low' | 'medium' | [0-5]")
        print("\nValid Pattern: <WAKE> <DEVICE> <ACTION> <VALUE>")
        print("Example: 'hey light turn on'")
    
    def listen_voice(self):
        """Listen to voice input and convert to text"""
        recognizer = sr.Recognizer()
        
        print("\nListening... Speak now!")
        
        try:
            with sr.Microphone() as source:
                recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio = recognizer.listen(source, timeout=5, phrase_time_limit=5)
            
            print("Converting speech to text...")
            text = recognizer.recognize_google(audio)
            print(f"Recognized: '{text}'")
            return text
        
        except sr.WaitTimeoutError:
            print("No speech detected. Timeout.")
            return None
        except sr.UnknownValueError:
            print("Could not understand audio")
            return None
        except sr.RequestError as e:
            print(f"Error with speech recognition service: {e}")
            return None
        except Exception as e:
            print(f"Error: {e}")
            return None


def main():
    # Create FSM instance
    fsm = VoiceCommandFSM()
    
    print("="*70)
    print("  VOICE COMMAND RECOGNITION SYSTEM")
    print("  Theory of Computation Project")
    print("="*70)
    
    # Show formal definition
    fsm.show_state_diagram()
    fsm.show_grammar()
    fsm.show_device_states()
    
    print("\n" + "="*70)
    print("VOICE INPUT MODE")
    print("="*70)
    print("Options:")
    print("  1. Type 'voice' - Use microphone for voice input")
    print("  2. Type command directly - Text input")
    print("  3. Type 'help' - See examples")
    print("  4. Type 'devices' - Show device states")
    print("  5. Type 'exit' - Quit")
    print("="*70)
    
    # Interactive loop
    while True:
        try:
            user_input = input("\nInput: ").strip()
            
            if not user_input:
                continue
            
            if user_input.lower() == 'exit':
                print("\nExiting... Goodbye!")
                break
            
            elif user_input.lower() == 'voice':
                command = fsm.listen_voice()
                if command:
                    fsm.process(command)
                    fsm.show_device_states()
                continue
            
            elif user_input.lower() == 'help':
                print("\n" + "="*70)
                print("EXAMPLE VOICE COMMANDS")
                print("="*70)
                print("Valid commands (WAKE DEVICE ACTION VALUE):")
                print("  hey light turn on")
                print("  hey fan set high")
                print("  hey tv turn off")
                print("  hey ac set 22")
                print("  hey door open up")
                print("  hey music set medium")
                print("  hey thermostat increase up")
                print("\nInvalid commands:")
                print("  light turn on (missing wake word)")
                print("  hey light on (missing action)")
                print("  hey turn on (missing device)")
                continue
            
            elif user_input.lower() == 'devices':
                fsm.show_device_states()
                continue
            
            # Process the command
            fsm.process(user_input)
            fsm.show_device_states()
            
        except KeyboardInterrupt:
            print("\n\nExiting... Goodbye!")
            break
        except Exception as e:
            print(f"\nError: {e}")


if __name__ == "__main__":
    main()
