import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';
import 'package:http/http.dart' as http;
import 'package:shared_preferences/shared_preferences.dart';

const apiBaseUrl = String.fromEnvironment(
  'PEOPLEFLOW_API',
  defaultValue: 'http://10.0.2.2:8000/api/v1',
);

void main() => runApp(const PeopleFlowApp());

class ApiService {
  String? token;
  Map<String, dynamic>? currentUser;

  Future<void> restore() async {
    final prefs = await SharedPreferences.getInstance();
    token = prefs.getString('access_token');
    if (token != null) {
      try { currentUser = await getMap('/auth/me'); }
      catch (_) { await logout(); }
    }
  }

  Future<void> login(String email, String password) async {
    final response = await http.post(
      Uri.parse('$apiBaseUrl/auth/login'),
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode({'email': email, 'password': password}),
    );
    if (response.statusCode != 200) {
      throw Exception('Unable to sign in. Check your credentials and workspace.');
    }
    final data = jsonDecode(response.body) as Map<String, dynamic>;
    token = data['access_token'] as String;
    final prefs = await SharedPreferences.getInstance();
    await prefs.setString('access_token', token!);
    currentUser = await getMap('/auth/me');
  }

  Future<Map<String, dynamic>> getMap(String path) async {
    final response = await http.get(Uri.parse('$apiBaseUrl$path'), headers: {'Authorization': 'Bearer $token'});
    if (response.statusCode < 200 || response.statusCode >= 300) throw Exception(_detail(response.body));
    return jsonDecode(response.body) as Map<String, dynamic>;
  }

  Future<List<Map<String, dynamic>>> getList(String path) async {
    final response = await http.get(Uri.parse('$apiBaseUrl$path'), headers: {'Authorization': 'Bearer $token'});
    if (response.statusCode < 200 || response.statusCode >= 300) throw Exception(_detail(response.body));
    return (jsonDecode(response.body) as List).cast<Map<String, dynamic>>();
  }

  Future<void> checkIn() async => _post('/attendance/check-in');
  Future<void> checkOut() async => _post('/attendance/check-out');

  Future<void> _post(String path) async {
    if (token == null) throw Exception('Please sign in again.');
    final response = await http.post(
      Uri.parse('$apiBaseUrl$path'),
      headers: {'Authorization': 'Bearer $token'},
    );
    if (response.statusCode < 200 || response.statusCode >= 300) {
      final detail = _detail(response.body);
      throw Exception(detail);
    }
  }

  String _detail(String body) {
    try {
      final value = jsonDecode(body) as Map<String, dynamic>;
      return value['detail']?.toString() ?? 'Something went wrong.';
    } catch (_) {
      return 'Something went wrong. Please try again.';
    }
  }

  Future<void> logout() async {
    token = null;
    final prefs = await SharedPreferences.getInstance();
    await prefs.remove('access_token');
  }
}

class PeopleFlowApp extends StatefulWidget {
  const PeopleFlowApp({super.key});
  @override
  State<PeopleFlowApp> createState() => _PeopleFlowAppState();
}

class _PeopleFlowAppState extends State<PeopleFlowApp> {
  final api = ApiService();
  bool ready = false;
  @override
  void initState() {
    super.initState();
    api.restore().then((_) => setState(() => ready = true));
  }

  @override
  Widget build(BuildContext context) {
    const seed = Color(0xFF3CB58A);
    return MaterialApp(
      debugShowCheckedModeBanner: false,
      title: 'PeopleFlow',
      theme: ThemeData(
        brightness: Brightness.dark,
        scaffoldBackgroundColor: const Color(0xFF101714),
        colorScheme: ColorScheme.fromSeed(seedColor: seed, brightness: Brightness.dark, surface: const Color(0xFF19221E)),
        textTheme: GoogleFonts.manropeTextTheme(ThemeData.dark().textTheme),
        useMaterial3: true,
      ),
      home: !ready
          ? const Scaffold(body: Center(child: CircularProgressIndicator()))
          : api.token == null
              ? LoginScreen(api: api, onSignedIn: () => setState(() {}))
              : HomeScreen(api: api, onSignOut: () => setState(() {})),
    );
  }
}

class LoginScreen extends StatefulWidget {
  const LoginScreen({super.key, required this.api, required this.onSignedIn});
  final ApiService api;
  final VoidCallback onSignedIn;
  @override
  State<LoginScreen> createState() => _LoginScreenState();
}

class _LoginScreenState extends State<LoginScreen> {
  final email = TextEditingController();
  final password = TextEditingController();
  bool loading = false;
  String? error;

  Future<void> submit() async {
    setState(() { loading = true; error = null; });
    try {
      await widget.api.login(email.text.trim(), password.text);
      if (!mounted) return;
      widget.onSignedIn();
    } catch (e) {
      setState(() => error = e.toString().replaceFirst('Exception: ', ''));
    } finally {
      if (mounted) setState(() => loading = false);
    }
  }

  @override
  void dispose() {
    email.dispose();
    password.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => Scaffold(
    body: SafeArea(
      child: Center(
        child: SingleChildScrollView(
          padding: const EdgeInsets.all(28),
          child: ConstrainedBox(
            constraints: const BoxConstraints(maxWidth: 420),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const BrandMark(),
                const SizedBox(height: 42),
                const Text('Your workday,\nin balance.', style: TextStyle(fontSize: 34, height: 1.12, fontWeight: FontWeight.w800, letterSpacing: -1.5)),
                const SizedBox(height: 12),
                Text('Sign in to your PeopleFlow workspace.', style: TextStyle(color: Colors.white.withOpacity(.58), fontSize: 14)),
                const SizedBox(height: 30),
                const FieldLabel('WORK EMAIL'),
                TextField(controller: email, keyboardType: TextInputType.emailAddress, decoration: const InputDecoration(hintText: 'you@company.com')),
                const SizedBox(height: 17),
                const FieldLabel('PASSWORD'),
                TextField(controller: password, obscureText: true, onSubmitted: (_) => submit(), decoration: const InputDecoration(hintText: 'Enter your password')),
                if (error != null) Padding(padding: const EdgeInsets.only(top: 12), child: Text(error!, style: const TextStyle(color: Color(0xFFFF9B85), fontSize: 12))),
                const SizedBox(height: 22),
                SizedBox(width: double.infinity, height: 52, child: FilledButton(onPressed: loading ? null : submit, child: loading ? const SizedBox(width: 20, height: 20, child: CircularProgressIndicator(strokeWidth: 2)) : const Text('Sign in'))),
                const SizedBox(height: 16),
                Center(child: Text('A healthier workday starts here.', style: TextStyle(color: Colors.white.withOpacity(.35), fontSize: 11))),
              ],
            ),
          ),
        ),
      ),
    ),
  );
}

class HomeScreen extends StatefulWidget {
  const HomeScreen({super.key, required this.api, required this.onSignOut});
  final ApiService api;
  final VoidCallback onSignOut;
  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  int tab = 0;
  bool checkedIn = false;
  bool busy = false;
  bool loadingData = true;
  String? message;
  List<Map<String, dynamic>> attendanceRecords = [];
  List<Map<String, dynamic>> leaveRequests = [];
  List<Map<String, dynamic>> wellnessEntries = [];
  List<Map<String, dynamic>> wellnessGoals = [];
  List<Map<String, dynamic>> awards = [];

  @override
  void initState() {
    super.initState();
    _loadData();
  }

  Future<void> _loadData() async {
    try {
      final results = await Future.wait([
        widget.api.getList('/attendance/me?limit=30'),
        widget.api.getList('/leave-requests/me'),
        widget.api.getList('/wellness/entries/me'),
        widget.api.getList('/wellness/goals'),
        widget.api.getList('/awards/me'),
      ]);
      final records = results[0];
      final today = DateTime.now().toUtc().toIso8601String().substring(0, 10);
      if (!mounted) return;
      setState(() {
        attendanceRecords = records;
        leaveRequests = results[1];
        wellnessEntries = results[2];
        wellnessGoals = results[3];
        awards = results[4];
        checkedIn = records.any((row) => row['work_date'] == today && row['check_out_at'] == null);
        loadingData = false;
      });
    } catch (e) {
      if (!mounted) return;
      setState(() { loadingData = false; message = e.toString().replaceFirst('Exception: ', ''); });
    }
  }

  Future<void> attendanceAction() async {
    setState(() { busy = true; message = null; });
    try {
      if (checkedIn) {
        await widget.api.checkOut();
      } else {
        await widget.api.checkIn();
      }
      setState(() { checkedIn = !checkedIn; message = checkedIn ? 'You are checked in. Have a great day!' : 'You have checked out. Nice work today!'; });
      await _loadData();
    } catch (e) {
      setState(() => message = e.toString().replaceFirst('Exception: ', ''));
    } finally {
      setState(() => busy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final pages = [
      _homePage(),
      _attendancePage(),
      _requestsPage(),
      _wellnessPage(),
      _awardsPage(),
    ];
    return Scaffold(
      appBar: AppBar(
        title: const BrandMark(compact: true),
        actions: [IconButton(onPressed: () async { await widget.api.logout(); widget.onSignOut(); }, icon: const Icon(Icons.logout_rounded))],
      ),
      body: SafeArea(child: IndexedStack(index: tab, children: pages)),
      bottomNavigationBar: NavigationBar(
        selectedIndex: tab,
        onDestinationSelected: (value) => setState(() => tab = value),
        destinations: const [
          NavigationDestination(icon: Icon(Icons.home_outlined), selectedIcon: Icon(Icons.home_rounded), label: 'Home'),
          NavigationDestination(icon: Icon(Icons.schedule_outlined), selectedIcon: Icon(Icons.schedule_rounded), label: 'Attendance'),
          NavigationDestination(icon: Icon(Icons.inbox_outlined), selectedIcon: Icon(Icons.inbox_rounded), label: 'Requests'),
          NavigationDestination(icon: Icon(Icons.favorite_border), selectedIcon: Icon(Icons.favorite), label: 'Wellness'),
          NavigationDestination(icon: Icon(Icons.workspace_premium_outlined), selectedIcon: Icon(Icons.workspace_premium), label: 'Awards'),
        ],
      ),
    );
  }

  Widget _homePage() => ListView(
    padding: const EdgeInsets.fromLTRB(20, 12, 20, 24),
    children: [
      Text('THURSDAY · DECEMBER 17', style: TextStyle(color: Colors.white.withOpacity(.42), fontSize: 10, letterSpacing: 1.3, fontWeight: FontWeight.w700)),
      const SizedBox(height: 8),
      Text('Good morning, ${widget.api.currentUser?['full_name'] ?? 'there'} ☀️', style: const TextStyle(fontSize: 24, fontWeight: FontWeight.w800, letterSpacing: -.8)),
      const SizedBox(height: 5),
      Text('Take a breath. You’ve got this.', style: TextStyle(color: Colors.white.withOpacity(.55), fontSize: 13)),
      const SizedBox(height: 22),
      Container(
        padding: const EdgeInsets.all(20),
        decoration: BoxDecoration(gradient: const LinearGradient(colors: [Color(0xFF245B43), Color(0xFF173C30)]), borderRadius: BorderRadius.circular(22)),
        child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          const Text('TODAY’S ATTENDANCE', style: TextStyle(color: Color(0xFFB6DCC5), fontSize: 10, letterSpacing: 1.2, fontWeight: FontWeight.w700)),
          const SizedBox(height: 10),
          Text(checkedIn ? 'You’re checked in' : 'Ready to start?', style: const TextStyle(fontSize: 21, fontWeight: FontWeight.w800)),
          const SizedBox(height: 5),
          Text(checkedIn ? 'Your workday is in progress.' : 'Check in when you arrive at work.', style: TextStyle(color: Colors.white.withOpacity(.65), fontSize: 12)),
          const SizedBox(height: 18),
          SizedBox(width: double.infinity, height: 48, child: FilledButton.tonal(onPressed: busy ? null : attendanceAction, child: busy ? const CircularProgressIndicator() : Text(checkedIn ? 'Check out' : 'Check in'))),
          if (message != null) Padding(padding: const EdgeInsets.only(top: 10), child: Text(message!, style: const TextStyle(fontSize: 11, color: Colors.white))),
        ]),
      ),
      const SizedBox(height: 22),
      const SectionHeading('Your day', 'A little progress goes a long way'),
      const SizedBox(height: 12),
      Row(children: const [
        Expanded(child: MiniStat(icon: Icons.event_available_rounded, title: '12 days', subtitle: 'Leave balance', color: Color(0xFFB6D8F0))),
        SizedBox(width: 10),
        Expanded(child: MiniStat(icon: Icons.local_fire_department_rounded, title: '5 days', subtitle: 'Current streak', color: Color(0xFFFFC38C))),
      ]),
      const SizedBox(height: 22),
      const SectionHeading('Wellness today', 'Your goals, at a glance'),
      const SizedBox(height: 12),
      const MetricTile(icon: Icons.directions_walk_rounded, title: 'Daily steps', value: '5,820', target: '8,000 steps', progress: .72, color: Color(0xFF55C99A)),
      const MetricTile(icon: Icons.water_drop_rounded, title: 'Water intake', value: '1.5 L', target: '2.5 litres', progress: .60, color: Color(0xFF64B7EA)),
      const MetricTile(icon: Icons.bedtime_rounded, title: 'Sleep', value: '7h 20m', target: '8 hours', progress: .91, color: Color(0xFFB59AE9)),
    ],
  );

  Widget _attendancePage() => ListView(padding: const EdgeInsets.all(20), children: [
    const SectionHeading('Attendance history', 'Your check-ins and completed shifts'),
    const SizedBox(height: 14),
    if (loadingData) const Center(child: CircularProgressIndicator()),
    if (!loadingData && attendanceRecords.isEmpty) const Text('No attendance records yet.', style: TextStyle(color: Color(0xFFB3C0B7))),
    ...attendanceRecords.map((row) => Container(margin: const EdgeInsets.only(bottom: 9), padding: const EdgeInsets.all(15), decoration: BoxDecoration(color: const Color(0xFF1B2922), borderRadius: BorderRadius.circular(15)), child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
      Text(row['work_date']?.toString() ?? '', style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 13)),
      const SizedBox(height: 7),
      Text('In  ${_clock(row['check_in_at'])}     Out  ${_clock(row['check_out_at'])}', style: const TextStyle(color: Color(0xFFB3C0B7), fontSize: 11)),
      if (row['working_minutes'] != null) Text('${(row['working_minutes'] as num) ~/ 60}h ${(row['working_minutes'] as num) % 60}m worked', style: const TextStyle(color: Color(0xFF6FD3A3), fontSize: 11)),
    ]))),
  ]);

  Widget _requestsPage() => ListView(padding: const EdgeInsets.all(20), children: [
    const SectionHeading('My requests', 'Leave requests and their latest status'),
    const SizedBox(height: 14),
    if (loadingData) const Center(child: CircularProgressIndicator()),
    if (!loadingData && leaveRequests.isEmpty) const Text('You have not submitted any leave requests.', style: TextStyle(color: Color(0xFFB3C0B7))),
    ...leaveRequests.map((row) => Container(margin: const EdgeInsets.only(bottom: 9), padding: const EdgeInsets.all(15), decoration: BoxDecoration(color: const Color(0xFF1B2922), borderRadius: BorderRadius.circular(15)), child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
      Text('${row['start_date']} – ${row['end_date']}', style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 13)),
      const SizedBox(height: 6),
      Text(row['reason']?.toString() ?? '', style: const TextStyle(color: Color(0xFFB3C0B7), fontSize: 11)),
      const SizedBox(height: 6),
      Text(row['status']?.toString().toUpperCase() ?? '', style: const TextStyle(color: Color(0xFF6FD3A3), fontSize: 10, fontWeight: FontWeight.w800)),
    ]))),
  ]);

  String _clock(dynamic value) {
    if (value == null) return '—';
    final date = DateTime.tryParse(value.toString())?.toLocal();
    if (date == null) return '—';
    final hour = date.hour % 12 == 0 ? 12 : date.hour % 12;
    return '${hour.toString().padLeft(2, '0')}:${date.minute.toString().padLeft(2, '0')} ${date.hour >= 12 ? 'PM' : 'AM'}';
  }
  Widget _wellnessPage() => ListView(padding: const EdgeInsets.all(20), children: [
    const Text('WELLNESS', style: TextStyle(color: Color(0xFF83C9A4), fontSize: 10, letterSpacing: 1.4, fontWeight: FontWeight.w700)),
    const SizedBox(height: 8),
    const Text('Feel good,\ndo more.', style: TextStyle(fontSize: 29, fontWeight: FontWeight.w800, height: 1.1)),
    const SizedBox(height: 8),
    Text('Your daily habits are adding up.', style: TextStyle(color: Colors.white.withOpacity(.55), fontSize: 12)),
    const SizedBox(height: 20),
    Container(padding: const EdgeInsets.all(20), decoration: BoxDecoration(color: const Color(0xFF1B2922), borderRadius: BorderRadius.circular(20)), child: Row(children: [
      const SizedBox(width: 92, height: 92, child: CircularProgressIndicator(value: .76, strokeWidth: 8, backgroundColor: Color(0xFF34483B), color: Color(0xFF57C995))),
      const SizedBox(width: 20),
      const Expanded(child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [Text('76 / 100', style: TextStyle(fontSize: 23, fontWeight: FontWeight.w800)), SizedBox(height: 4), Text('Your wellness score', style: TextStyle(color: Color(0xFFB3C0B7), fontSize: 11)), SizedBox(height: 7), Text('You’re building great habits.', style: TextStyle(color: Color(0xFF6FD3A3), fontSize: 10))])),
    ])),
    const SizedBox(height: 20),
    const SectionHeading('Your metrics', 'Manually entered and connected data are labelled separately'),
    const SizedBox(height: 12),
    const MetricTile(icon: Icons.directions_walk_rounded, title: 'Daily steps', value: '5,820', target: 'Goal · 8,000 steps', progress: .72, color: Color(0xFF55C99A)),
    const MetricTile(icon: Icons.water_drop_rounded, title: 'Water intake', value: '1.5 L', target: 'Goal · 2,500 ml', progress: .60, color: Color(0xFF64B7EA)),
    const MetricTile(icon: Icons.bedtime_rounded, title: 'Sleep', value: '7h 20m', target: 'Goal · 8 hours', progress: .91, color: Color(0xFFB59AE9)),
    const SizedBox(height: 16),
    Container(padding: const EdgeInsets.all(18), decoration: BoxDecoration(color: const Color(0xFF1B2922), borderRadius: BorderRadius.circular(18)), child: const Column(crossAxisAlignment: CrossAxisAlignment.start, children: [Text('THIS WEEK’S CHALLENGE', style: TextStyle(color: Color(0xFF83C9A4), fontSize: 9, letterSpacing: 1.2, fontWeight: FontWeight.w700)), SizedBox(height: 8), Text('Move more, feel better', style: TextStyle(fontWeight: FontWeight.w700, fontSize: 16)), SizedBox(height: 5), Text('7 days left · 86 participants', style: TextStyle(color: Color(0xFFB3C0B7), fontSize: 11))])),
  ]);

  Widget _awardsPage() => ListView(padding: const EdgeInsets.all(20), children: [
    const SectionHeading('My recognition', 'Your milestones and achievements'),
    const SizedBox(height: 14),
    if (loadingData) const Center(child: CircularProgressIndicator()),
    if (!loadingData && awards.isEmpty) const Text('No awards yet. Keep building healthy habits!', style: TextStyle(color: Color(0xFFB3C0B7))),
    ...awards.map((award) => Container(margin: const EdgeInsets.only(bottom: 9), padding: const EdgeInsets.all(16), decoration: BoxDecoration(color: const Color(0xFF1B2922), borderRadius: BorderRadius.circular(15)), child: Row(children: [
      const Icon(Icons.workspace_premium_rounded, color: Color(0xFFFFC66D), size: 28),
      const SizedBox(width: 12),
      Expanded(child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [Text(award['reason']?.toString() ?? 'Achievement', style: const TextStyle(fontSize: 12, fontWeight: FontWeight.w700)), const SizedBox(height: 4), Text(award['period_key']?.toString() ?? '', style: const TextStyle(color: Color(0xFFB3C0B7), fontSize: 10))])),
      Text('+${award['points']} pts', style: const TextStyle(color: Color(0xFFFFC66D), fontSize: 12, fontWeight: FontWeight.w800)),
    ]))),
  ]);
  Widget _simplePage(String title, String subtitle, IconData icon) => Center(child: Padding(padding: const EdgeInsets.all(30), child: Column(mainAxisSize: MainAxisSize.min, children: [Icon(icon, size: 38, color: const Color(0xFF65C99B)), const SizedBox(height: 14), Text(title, style: const TextStyle(fontSize: 22, fontWeight: FontWeight.w800)), const SizedBox(height: 7), Text(subtitle, textAlign: TextAlign.center, style: TextStyle(color: Colors.white.withOpacity(.55), fontSize: 12))])));
}

class BrandMark extends StatelessWidget {
  const BrandMark({super.key, this.compact = false});
  final bool compact;
  @override
  Widget build(BuildContext context) => Row(mainAxisSize: MainAxisSize.min, children: [Container(width: 31, height: 31, decoration: BoxDecoration(color: const Color(0xFF3CB58A), borderRadius: BorderRadius.circular(10)), child: const Icon(Icons.waves_rounded, color: Color(0xFF102019), size: 20)), const SizedBox(width: 9), Text(compact ? 'peopleflow' : 'peopleflow', style: const TextStyle(fontSize: 19, fontWeight: FontWeight.w800, letterSpacing: -.8))]);
}
class FieldLabel extends StatelessWidget {
  const FieldLabel(this.label,{super.key}); final String label;
  @override Widget build(BuildContext context)=>Padding(padding: const EdgeInsets.only(bottom: 8),child:Text(label,style:TextStyle(color:Colors.white.withOpacity(.55),fontSize:9,letterSpacing:1.1,fontWeight:FontWeight.w700)));
}
class SectionHeading extends StatelessWidget {
  const SectionHeading(this.title,this.subtitle,{super.key}); final String title,subtitle;
  @override Widget build(BuildContext context)=>Column(crossAxisAlignment:CrossAxisAlignment.start,children:[Text(title,style:const TextStyle(fontSize:16,fontWeight:FontWeight.w800)),const SizedBox(height:4),Text(subtitle,style:TextStyle(color:Colors.white.withOpacity(.48),fontSize:10))]);
}
class MiniStat extends StatelessWidget {
  const MiniStat({super.key,required this.icon,required this.title,required this.subtitle,required this.color});
  final IconData icon; final String title,subtitle; final Color color;
  @override Widget build(BuildContext context)=>Container(padding:const EdgeInsets.all(14),decoration:BoxDecoration(color:const Color(0xFF1B2922),borderRadius:BorderRadius.circular(16)),child:Row(children:[Icon(icon,color:color,size:21),const SizedBox(width:10),Column(crossAxisAlignment:CrossAxisAlignment.start,children:[Text(title,style:const TextStyle(fontSize:15,fontWeight:FontWeight.w800)),Text(subtitle,style:TextStyle(color:Colors.white.withOpacity(.5),fontSize:9))])]));
}
class MetricTile extends StatelessWidget {
  const MetricTile({super.key,required this.icon,required this.title,required this.value,required this.target,required this.progress,required this.color});
  final IconData icon; final String title,value,target; final double progress; final Color color;
  @override Widget build(BuildContext context)=>Container(margin:const EdgeInsets.only(bottom:9),padding:const EdgeInsets.all(14),decoration:BoxDecoration(color:const Color(0xFF1B2922),borderRadius:BorderRadius.circular(15)),child:Column(children:[Row(children:[Icon(icon,color:color,size:18),const SizedBox(width:9),Expanded(child:Text(title,style:const TextStyle(fontSize:11,fontWeight:FontWeight.w700))),Text(value,style:const TextStyle(fontSize:13,fontWeight:FontWeight.w800))]),const SizedBox(height:10),ClipRRect(borderRadius:BorderRadius.circular(20),child:LinearProgressIndicator(value:progress,minHeight:5,backgroundColor:const Color(0xFF34483B),color:color)),const SizedBox(height:6),Align(alignment:Alignment.centerLeft,child:Text(target,style:TextStyle(color:Colors.white.withOpacity(.45),fontSize:9))) ]));
}
