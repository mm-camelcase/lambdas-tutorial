## Some remarks on syntax
- One can put modifiers on the parameters of a lambda expression
	- The final keyword
	- Annotations 
- It is not possible to declare the return type of a lambda expression. The compiler infers it from the target type
- We can also omit the types of the parameters, this code

```java
(String s1, String s2) -> {
	System.out.println("I am comparing strings");
	return Integer.compare(s1.length(), s2.length());
};
```

becomes

```java
(s1, s2) -> {
	System.out.println("I am comparing strings");
	return Integer.compare(s1.length(), s2.length());
};
```