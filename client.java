import java.io.*;
import java.net.Socket;
import java.util.Scanner;

public class Client {

    private Socket socket;
    private PrintWriter out;
    private BufferedReader in;
    private Scanner keyboard;

    public Client() {
        keyboard = new Scanner(System.in);
    }

    public void connect(String host, int port) {
        try {
            socket = new Socket(host, port);

            out = new PrintWriter(socket.getOutputStream(), true);
            in = new BufferedReader(
                    new InputStreamReader(socket.getInputStream()));

            System.out.println("Connected to server.");

        } catch (IOException e) {
            System.out.println("Connection failed.");
            e.printStackTrace();
        }
    }

    public void joinBoard() {

        System.out.print("Username: ");
        String username = keyboard.nextLine();

        out.println("JOIN:" + username);
    }

    public void commandLoop() {

        while (true) {

            System.out.print("> ");
            String command = keyboard.nextLine();

            if (command.equalsIgnoreCase("%exit")) {
                break;
            }

            out.println(command);

            try {

                String response = in.readLine();

                if (response != null) {
                    System.out.println(response);
                }

            } catch (IOException e) {
                e.printStackTrace();
                break;
            }
        }
    }

    public void disconnect() {

        try {

            if (socket != null)
                socket.close();

        } catch (IOException e) {
            e.printStackTrace();
        }
    }

    public static void main(String[] args) {

        Client client = new Client();

        client.connect("localhost", 5000);

        client.joinBoard();

        client.commandLoop();

        client.disconnect();
    }
}
