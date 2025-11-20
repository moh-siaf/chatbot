import 'package:flutter/material.dart';
import 'package:get/get.dart';
import '../Screen/ChatScreen.dart';
import '../models/conversation.dart';
import 'chat_message.dart';
import 'chat_repository.dart';

class ChatController extends GetxController {
  final TextEditingController textController = TextEditingController();
  var conversations = <Conversation>[].obs;
  var messages = <ChatMessage>[].obs;
  final ChatRepository _chatRepo = ChatRepository();
  late final String _chatId ; // ثابت لمستخدم واحد
  var isLoading = false.obs;

  // في chat_controller.dart
  @override
  void onInit() {
    super.onInit();
    // 1. نقرأ الوسيط (argument) الذي تم تمريره من الشاشة السابقة
    final passedChatId = Get.arguments as String?;

    // 2. نقرر: هل هي محادثة قديمة أم جديدة؟
    if (passedChatId != null) {
      // محادثة قديمة: استخدم الـ ID وقم بتحميل الرسائل
      _chatId = passedChatId;
      loadMessages(); // نستدعي دالة تحميل الرسائل الموجودة لديك
    } else {
      // محادثة جديدة: أنشئ ID جديد
      _chatId = "chat_${DateTime.now().millisecondsSinceEpoch}";
    }
  }

  // 🟢 تحميل الرسائل من السيرفر
  // في ChatController.dart
  Future<void> loadMessages() async {
    isLoading.value = true;
    // لا نمرر قيمة هنا، بل نعتمد على _chatId الذي تم تعيينه في onInit
    final loadedMessages = await _chatRepo.getMessages(_chatId);
    messages.value = loadedMessages.map((msg) => ChatMessage(
      text: msg['text'],
      isUser: msg['isUser'] == 1,
    )).toList();
    isLoading.value = false;
  }



  void sendMessage() async {
    final messageText = textController.text;
    if (messageText.isEmpty) return;

    messages.add(ChatMessage(text: messageText, isUser: true));
    textController.clear();
    isLoading.value = true;

    final botResponse = await _chatRepo.sendMessageToApi(_chatId, messageText);

    messages.add(ChatMessage(text: botResponse, isUser: false));
    isLoading.value = false;
  }
}
