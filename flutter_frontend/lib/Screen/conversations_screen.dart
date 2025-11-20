import 'dart:io';

import 'package:flutter/material.dart';
import 'package:get/get.dart';
import '../Controller/conversations_controller.dart';


class ConversationsScreen extends StatelessWidget {
  const ConversationsScreen({super.key});

  @override
  Widget build(BuildContext context) {
    final ConversationsController controller = Get.put(ConversationsController());

    return Scaffold(
      appBar: AppBar(title: const Text("المحادثات"),

      ),
      // في conversations_screen.dart
      body: Obx(() {
        // يمكنك إضافة مؤشر تحميل أولي هنا إذا أردت
        if (controller.conversations.isEmpty) {
          return const Center(child: Text("No conversations yet. Pull to refresh."));
        }

        // --- هذا هو التعديل الرئيسي ---
        return RefreshIndicator(
          // 1. onRefresh: نحدد الدالة التي سيتم استدعاؤها عند السحب
          onRefresh: controller.fetchConversations,

          // 2. child: نضع الـ ListView كابن له
          // في conversations_screen.dart، داخل RefreshIndicator

          child: ListView.builder(
            // إضافة padding حول القائمة بأكملها
            padding: const EdgeInsets.all(8.0),
            itemCount: controller.conversations.length,
            itemBuilder: (context, index) {
              final chat = controller.conversations[index];

              // --- البطاقة الأنيقة الجديدة ---
              return Card(
                elevation: 2.0, // ظل خفيف لإعطاء عمق
                margin: const EdgeInsets.symmetric(vertical: 6.0),
                shape: RoundedRectangleBorder(
                  borderRadius: BorderRadius.circular(12.0),
                ),
                child: InkWell( // لجعل البطاقة قابلة للنقر مع تأثير بصري
                  borderRadius: BorderRadius.circular(12.0),
                  onTap: () => controller.goToChat(chat['id']),
                  child: Padding(

                    padding: const EdgeInsets.all(16.0),

                    // في conversations_screen.dart، داخل Padding

                    child: Row(
                      children: [
                        // أيقونة دائرية (تبقى كما هي)
                        CircleAvatar(
                          backgroundColor: Theme.of(context).primaryColor.withOpacity(0.1),
                          child: Icon(
                            Icons.chat_bubble_outline,
                            color: Theme.of(context).primaryColor,
                          ),
                        ),
                        const SizedBox(width: 16.0),

                        // عمود للعنوان وآخر رسالة (يبقى كما هو)
                        Expanded(
                          child: Column(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              Text(
                                chat['title'] ?? 'Untitled Chat',
                                style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 16),
                                maxLines: 1,
                                overflow: TextOverflow.ellipsis,
                              ),
                              const SizedBox(height: 4.0),
                              Text(
                                chat['last_message'] ?? '...',
                                style: TextStyle(color: Colors.grey[600], fontSize: 14),
                                maxLines: 1,
                                overflow: TextOverflow.ellipsis,
                              ),
                            ],
                          ),
                        ),

                        // --- هذا هو الزر الجديد ---
                        IconButton(
                          icon: Icon(Icons.delete_outline, color: Colors.red[300]),
                          onPressed: () {
                            // إظهار رسالة تأكيد قبل الحذف
                            Get.defaultDialog(
                              title: "Confirm Deletion",
                              middleText: "Are you sure you want to delete this conversation?",
                              textConfirm: "Delete",
                              textCancel: "Cancel",
                              confirmTextColor: Colors.white,
                              onConfirm: () {
                                // إغلاق الحوار واستدعاء دالة الحذف
                                Get.back();
                                controller.deleteConversation(chat['id']);
                                SocketException.closed();
                              },
                            );
                          },
                        ),
                        // -------------------------
                      ],
                    ),

                  ),
                ),
              );
              // --------------------------
            },
          ),

        );
        // --------------------------------
      }),

      floatingActionButton: FloatingActionButton(
        onPressed: controller.createNewChat,
        child: const Icon(Icons.add),
      ),
    );
  }
}
