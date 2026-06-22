// VerifyStream.java
// Math-KAT sample: Java prime sieve → SHA-256 streaming verification
//
// Compile: javac VerifyStream.java
// Run:     java VerifyStream [count]
//
// Pipe:    java VerifyStream --pipe 1000 | math-kat verify --stdin

import java.security.MessageDigest;

public class VerifyStream {

    static String bytesToHex(byte[] bytes) {
        StringBuilder sb = new StringBuilder();
        for (byte b : bytes) sb.append(String.format("%02x", b));
        return sb.toString();
    }

    public static void main(String[] args) throws Exception {
        boolean pipeMode = false;
        int n = 1000;

        for (String arg : args) {
            if (arg.equals("--pipe")) {
                pipeMode = true;
            } else {
                n = Integer.parseInt(arg);
            }
        }

        String expected = "18ac898998c81cb9eb52d37be6cd452a3b19babedbdd5cc6e8ffff20e7c2b048";
        int limit = n < 6 ? 13 : (int)(n * (Math.log(n) + Math.log(Math.log(n))));

        MessageDigest md = MessageDigest.getInstance("SHA-256");
        StringBuilder output = new StringBuilder();

        // Sieve
        int size = (limit - 1) / 2;
        byte[] sieve = new byte[size];
        for (int i = 0; i < size; i++) sieve[i] = 1;

        if (!pipeMode) md.update("2\n".getBytes("ASCII"));
        else output.append("2\n");
        int count = 1;

        for (int p = 3; p * p <= limit && count < n; p += 2) {
            int idx = p / 2 - 1;
            if (sieve[idx] == 1) {
                int step = p;
                int start = p * p / 2 - 1;
                for (int i = start; i < size; i += step) sieve[i] = 0;
            }
        }

        for (int i = 0; i < size && count < n; i++) {
            if (sieve[i] == 1) {
                int prime = 2 * i + 1;
                String line = prime + "\n";
                if (!pipeMode) md.update(line.getBytes("ASCII"));
                else output.append(line);
                count++;
            }
        }

        if (pipeMode) {
            System.out.print(output.toString());
        } else {
            String computed = bytesToHex(md.digest());
            boolean match = computed.equals(expected);
            System.out.printf("A000040  %d primes  %s  sha256=%s...%n",
                count, match ? "\u2713 PASS" : "\u2717 FAIL", computed.substring(0, 16));
            System.out.println("No files written. No disk I/O.");
        }
    }
}
