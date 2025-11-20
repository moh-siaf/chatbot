import 'package:get/get.dart';
import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'dart:convert';
import '../Screen/ChatScreen.dart'; // تأكد من المسار الصحيح

class ConversationsController extends GetxController {
  var conversations = <Map<String, dynamic>>[].obs;
  final String _baseUrl = "xxxxxxx"; // <-- تأكد من IP

  @override
  void onInit( ) {
    super.onInit();
    fetchConversations();
  }

  // في conversations_controller.dart
  Future<void> fetchConversations() async {
    try {
      // لا نحتاج isLoading هنا لأن RefreshIndicator لديه مؤشر خاص به
      final response = await http.get(Uri.parse('$_baseUrl/chats' ));
      if (response.statusCode == 200) {
        conversations.value = List<Map<String, dynamic>>.from(jsonDecode(response.body));
      }
    } catch (e) {
      print("Error fetching conversations: $e");
      // يمكنك إضافة رسالة خطأ للمستخدم هنا إذا أردت
    }
  }


  // دالة للانتقال إلى محادثة موجودة
  // في conversations_controller.dart
  void goToChat(String chatId) {
    // نرسل الـ chatId كوسيط (argument) إلى الشاشة التالية
    Get.to(() => ChatScreen(), arguments: chatId);
  }

  void createNewChat() {
    // نرسل null للإشارة إلى أنها محادثة جديدة
    Get.to(() => ChatScreen(), arguments: null);
  }

  // في conversations_controller.dart

  void deleteConversation(String chatId) async {
    // 1. إرسال طلب الحذف إلى الخادم
    final response = await http.delete(Uri.parse('$_baseUrl/chats/$chatId' ));

    if (response.statusCode == 200) {
      // 2. إذا نجح الحذف، قم بإزالة المحادثة من القائمة في الواجهة فورًا
      conversations.removeWhere((chat) => chat['id'] == chatId);
      Get.snackbar(
        "Success",
        "Conversation deleted successfully.",
        snackPosition: SnackPosition.BOTTOM,
      );
    } else {
      // 3. في حالة الفشل، أظهر رسالة خطأ
      Get.snackbar(
        "Error",
        "Failed to delete conversation.",
        snackPosition: SnackPosition.BOTTOM,
        backgroundColor: Colors.red,
        colorText: Colors.white,
      );
    }
  }


}
