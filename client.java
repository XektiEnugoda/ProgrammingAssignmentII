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

            out = new PrintWriter(
                    socket.getOutputStream(),
                    true
            );

            in = new BufferedReader(
                    new InputStreamReader(
                            socket.getInputStream()
                    )
            );

            System.out.println(
                    "Connected to server."
            );

        }
        catch(IOException e) {

            System.out.println(
                    "Connection failed."
            );

            e.printStackTrace();
        }
    }

    public void sendRequest(String json) {

        out.println(json);
    }

    public void login() {

        System.out.print(
                "Username: "
        );

        String username =
                keyboard.nextLine();

        String json =
                "{"
                + "\"command\":\"login\","
                + "\"username\":\""
                + username
                + "\""
                + "}";

        sendRequest(json);
    }

    public void requestGroups() {

        String json =
                "{"
                + "\"command\":\"groups\""
                + "}";

        sendRequest(json);
    }

    public void postMessage() {

        System.out.print("Group ID: ");
        String group = keyboard.nextLine();

        System.out.print("Subject: ");
        String subject = keyboard.nextLine();

        System.out.print("Message: ");
        String body = keyboard.nextLine();

        String json =
            "{"
            + "\"command\":\"post\","
            + "\"group_id\":\"" + group + "\","
            + "\"subject\":\"" + subject + "\","
            + "\"body\":\"" + body + "\""
            + "}";

        sendRequest(json);
    }

    public void requestUsers() {

        System.out.print("Group ID: ");
        String group = keyboard.nextLine();

        String json =
            "{"
            + "\"command\":\"users\","
            + "\"group_id\":\""
            + group
            + "\""
            + "}";

        sendRequest(json);
    }   

    public void joinGroup() {

        System.out.print(
                "Group ID: "
        );

        String group =
                keyboard.nextLine();

        String json =
                "{"
                + "\"command\":\"join\","
                + "\"group_id\":\""
                + group
                + "\""
                + "}";

        sendRequest(json);
    }

    public void leaveGroup() {

        System.out.print(
                "Group ID: "
        );

        String group =
                keyboard.nextLine();

        String json =
                "{"
                + "\"command\":\"leave\","
                + "\"group_id\":\""
                + group
                + "\""
                + "}";

        sendRequest(json);
    }

    public void retrieveMessage() {

        System.out.print("Group ID: ");
        String group = keyboard.nextLine();

        System.out.print("Message ID: ");
        String id = keyboard.nextLine();

        String json =
            "{"
            + "\"command\":\"message\","
            + "\"group_id\":\""
            + group
            + "\","
            + "\"message_id\":\""
            + id
            + "\""
            + "}";

        sendRequest(json);
    }

    public void startListener() {

        Thread listener =
                new Thread(() -> {

                    try {

                        String line;

                        while((line = in.readLine()) != null) {

                            System.out.println(
                                    "\nSERVER: " + line
                            );

                            System.out.print("> ");
                        }

                    }
                    catch(IOException e) {

                        System.out.println(
                                "Connection lost."
                        );
                    }
                });

        listener.start();
    }

    public void commandLoop() {

        while(true) {

            System.out.println();
            System.out.println("1. Login");
            System.out.println("2. Groups");
            System.out.println("3. Join Group");
            System.out.println("4. Users");
            System.out.println("5. Retrieve Message");
            System.out.println("6. Leave Group");
            System.out.println("7. Post Message");
            System.out.println("8. Exit");

            System.out.print("> ");

            String choice =
                    keyboard.nextLine();

            switch(choice) {

                case "1":
                    login();
                    break;

                case "2":
                    requestGroups();
                    break;

                case "3":
                    joinGroup();
                    break;

                case "4":
                    requestUsers();
                    break;

                case "5":
                    retrieveMessage();
                    break;

                case "6":
                    leaveGroup();
                    break;

                case "7":
                    postMessage();
                    break;

                case "8":
                    sendRequest("{\"command\":\"quit\"}");
                    disconnect();
                    return;
                default:
                    System.out.println(
                            "Invalid option."
                    );
            }
        }
    }

    public void disconnect() {

        try {

            if(socket != null) {

                socket.close();
            }

        }
        catch(IOException e) {

            e.printStackTrace();
        }

        System.out.println(
                "Disconnected."
        );
    }

    public static void main(String[] args) {

        Client client =
                new Client();

        client.connect(
                "0.0.0.0",
                5000
        );

        client.startListener();

        client.commandLoop();

        client.disconnect();
    }
}
